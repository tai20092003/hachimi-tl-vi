from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

from hachimi_tl_vi.parallel import set_json_path, structural_qa, task_id, task_slice
from hachimi_tl_vi.translation_guard import TranslationQualityGuard

try:
    from scripts.source_queue_recovery import accepted_recovered_queue_refs
    from scripts.parallel_completion_admission import completion_hold_reasons
    from scripts.reviewed_external_import import IMPORT_ORIGIN, admit_reviewed_external_import, load_import_policy
    from scripts.sync_hachimi_source import iter_asset_string_leaves
except ModuleNotFoundError:
    from source_queue_recovery import accepted_recovered_queue_refs
    from parallel_completion_admission import completion_hold_reasons
    from reviewed_external_import import IMPORT_ORIGIN, admit_reviewed_external_import, load_import_policy
    from sync_hachimi_source import iter_asset_string_leaves


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


STAGING_ROOT = Path("work/asset_staging")
TEMPLATE_ROOT = "work/source_templates"


def open_asset_target(repo_root: Path, epoch: dict[str, Any], source_path: str) -> dict[str, Any] | None:
    """Staged copy of a story/home file that is still partly untranslated.

    The pinned queue commit carries the upstream file. It stays in the staging
    area, with the list of slots still holding source text, until every slot is
    translated, so a half-finished wave never ships Chinese text.
    """
    staged = repo_root / STAGING_ROOT / source_path
    if staged.exists():
        return load_json(staged)
    try:
        document = git_show_json(repo_root, epoch["source_queue_git_commit"], f"{TEMPLATE_ROOT}/{source_path}")
    except (subprocess.CalledProcessError, ValueError):
        return None
    return {
        "schema_version": 1, "epoch": epoch["epoch"], "source_path": source_path,
        "pending": [path for path, _ in iter_asset_string_leaves(document)], "document": document,
    }


def clear_untranslated_highlights(document: dict[str, Any]) -> None:
    """Highlighted words are not queued. An empty one is skipped by the client; a Chinese one is not."""
    for block in document.get("text_block_list") or []:
        words = block.get("color_text_info_list")
        if words:
            text = block.get("text") or ""
            block["color_text_info_list"] = [word if word and word in text else "" for word in words]


def git_show_json(repo_root: Path, ref: str, path: str) -> Any:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "show", f"{ref}:{path}"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return json.loads(proc.stdout)


def _entry_key(source: dict[str, Any]) -> str | None:
    path = source.get("json_path")
    if isinstance(path, list) and path:
        first = path[0]
        if isinstance(first, str):
            return first
    return None


def validate_result(
    *,
    epoch: dict[str, Any],
    marker: dict[str, Any],
    result: dict[str, Any],
    source_batch: dict[str, Any],
    quality_guard: TranslationQualityGuard | None = None,
    recovered_source_refs: tuple[str, ...] = (),
) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    batch = int(result.get("batch", -1))
    shard = int(result.get("shard", -1))
    expected_task_id = task_id(batch, shard)

    for obj_name, obj in (("marker", marker), ("result", result)):
        if obj.get("epoch") != epoch["epoch"]:
            errors.append(f"{obj_name}: epoch mismatch")
        if obj.get("task_id") != expected_task_id:
            errors.append(f"{obj_name}: task_id mismatch")
        if obj.get("source_commit") != epoch["source_commit"]:
            errors.append(f"{obj_name}: source_commit mismatch")
        if obj.get("source_queue_git_commit") not in (epoch["source_queue_git_commit"], *recovered_source_refs):
            errors.append(f"{obj_name}: source_queue_git_commit mismatch")

    if marker.get("qa_passed") is not True:
        errors.append("marker: qa_passed is not true")
    if result.get("status") != "complete":
        errors.append("result: status is not complete")
    if int(source_batch.get("batch", -1)) != batch:
        errors.append("source batch number mismatch")
    if source_batch.get("source_commit") != epoch["source_commit"]:
        errors.append("source batch upstream commit mismatch")

    source_entries = source_batch.get("entries")
    if not isinstance(source_entries, list):
        errors.append("source batch entries missing")
        return [], errors

    start, end = task_slice(len(source_entries), shard, int(epoch["task_size"]))
    if start >= len(source_entries):
        errors.append("shard does not exist in source batch")
        return [], errors
    if int(result.get("shard_start", -1)) != start or int(result.get("shard_end_exclusive", -1)) != end:
        errors.append("result shard bounds mismatch")

    result_entries = result.get("entries")
    if not isinstance(result_entries, list):
        errors.append("result entries missing")
        return [], errors
    if len(result_entries) != end - start:
        errors.append(f"result entry count {len(result_entries)} != expected {end - start}")

    by_index: dict[int, dict[str, Any]] = {}
    for item in result_entries:
        try:
            idx = int(item["entry_index"])
        except (KeyError, TypeError, ValueError):
            errors.append("result contains entry without valid entry_index")
            continue
        if idx in by_index:
            errors.append(f"duplicate entry_index {idx}")
        by_index[idx] = item

    operations: list[dict[str, Any]] = []
    for idx in range(start, end):
        source = source_entries[idx]
        item = by_index.get(idx)
        if item is None:
            errors.append(f"missing entry_index {idx}")
            continue

        for field in ("uid", "kind", "source_text", "source_fingerprint", "source_path", "json_path"):
            if item.get(field) != source.get(field):
                errors.append(f"entry {idx}: {field} mismatch")

        target = item.get("target_text")
        if not isinstance(target, str) or not target.strip():
            errors.append(f"entry {idx}: target_text is empty")
            continue
        if item.get("reviewed") is not True:
            errors.append(f"entry {idx}: reviewed is not true")

        source_text = str(source.get("source_text", ""))
        qa = structural_qa(
            source_text, target,
            source_path=source.get("source_path"),
            json_path=source.get("json_path"),
        )
        if not qa["passed"]:
            errors.append(f"entry {idx}: structural QA failed: {', '.join(qa['errors'])}")

        if quality_guard is not None:
            guard_errors = quality_guard.validate(
                source_text,
                target,
                uid=str(source.get("uid", "")) or None,
                key=_entry_key(source),
                source_path=str(source.get("source_path", "")) or None,
                json_path=source.get("json_path") if isinstance(source.get("json_path"), list) else None,
            )
            if guard_errors:
                errors.append(
                    f"entry {idx}: persistent quality guard failed: {', '.join(guard_errors)}"
                )

        operations.append(
            {
                "source_path": source["source_path"],
                "json_path": source["json_path"],
                "target_text": target,
                "entry_index": idx,
            }
        )

    expected_count = end - start
    marker_entry_count = marker.get("entry_count")
    marker_translated_count = marker.get("translated_count")
    if marker_entry_count is None:
        # Older parallel workers used translated_count on completion markers.
        # Keep those durable completions aggregatable instead of stranding valid
        # work solely because the protocol did not name entry_count explicitly.
        marker_entry_count = marker_translated_count
    elif marker_translated_count is not None:
        try:
            if int(marker_entry_count) != int(marker_translated_count):
                errors.append("marker count fields disagree")
        except (TypeError, ValueError):
            errors.append("marker count fields invalid")

    try:
        if int(marker_entry_count) != expected_count:
            errors.append("marker entry_count mismatch")
    except (TypeError, ValueError):
        errors.append("marker entry_count mismatch")
    if int(result.get("translated_count", -1)) != expected_count:
        errors.append("result translated_count mismatch")

    return operations, errors


def quarantine_invalid_completion(
    epoch_dir: Path, marker_path: Path, result_path: Path, errors: list[str]
) -> bool:
    """Preserve invalid completed evidence, then make only its stale unit reclaimable.

    Called only after the pinned source was successfully loaded and validated.
    An active unexpired/malformed claim is left untouched. The normal Git
    publication commits archive, marker removal and stale-claim release together.
    """
    group, name = marker_path.parent.name, marker_path.name
    claim_path = epoch_dir / "claims" / group / name
    claim: dict[str, Any] | None = None
    if claim_path.exists():
        try:
            claim = load_json(claim_path)
            if not isinstance(claim, dict):
                return False
            if claim.get("status") not in {"active", "released", "complete"}:
                return False
            if claim.get("status") == "active":
                expiry = datetime.fromisoformat(str(claim["lease_expires_at"]).replace("Z", "+00:00"))
                if expiry.tzinfo is None or expiry > datetime.now(timezone.utc):
                    return False
        except (OSError, KeyError, ValueError, TypeError):
            return False
    marker_bytes, result_bytes = marker_path.read_bytes(), result_path.read_bytes()
    evidence_id = hashlib.sha256(marker_bytes + b"\\0" + result_bytes).hexdigest()
    archive = epoch_dir / "quarantine" / group / marker_path.stem / evidence_id
    archive.mkdir(parents=True, exist_ok=True)
    for name_, data in (("completion.json", marker_bytes), ("result.json", result_bytes)):
        dst = archive / name_
        if dst.exists() and dst.read_bytes() != data:
            raise ValueError("quarantine evidence collision")
        if not dst.exists():
            dst.write_bytes(data)
    if claim is not None:
        prior_claim = archive / "claim.json"
        if not prior_claim.exists():
            prior_claim.write_bytes(claim_path.read_bytes())
        claim.update({
            "status": "released",
            "released_at": datetime.now(timezone.utc).isoformat(),
            "partial_result_path": result_path.relative_to(epoch_dir.parents[2]).as_posix(),
            "requeue_reason": "deterministic completion validation failure",
        })
        write_json(claim_path, claim)
    write_json(archive / "rejection.json", {
        "schema_version": 1,
        "errors": errors,
        "source": "strict aggregation validation",
    })
    marker_path.unlink()
    return True



def template_slot(document: Any, path: list[str]) -> tuple[list[str | int], Any]:
    """Resolve a pinned string path in an existing template: (typed path, value).

    Pinned locators spell list positions as strings; the writer needs integers.
    A slot that does not exist gives an empty path.
    """
    typed: list[str | int] = []
    for key in path:
        try:
            step: str | int = int(key) if isinstance(document, list) else key
            document = document[step]
        except (KeyError, IndexError, TypeError, ValueError):
            return [], None
        typed.append(step)
    return typed, document


def identity_indexes(entries: Any) -> list[int]:
    """Positions of upstream pack name/description entries in a pinned batch."""
    if not isinstance(entries, list):
        return []
    return [
        index for index, entry in enumerate(entries)
        if isinstance(entry, dict) and entry.get("source_path") == "info.json"
        and entry.get("json_path") in (["name"], ["description"])
    ]


def reviewed_asset_split_errors(repo_root: Path, epoch: dict[str, Any], batch: int, source_batch: dict[str, Any]) -> list[str]:
    """Empty only when a committed, reviewed split covers this exact pinned batch.

    The record names the identity entries that stay untouched and every upstream
    template (with its original SHA-256) that the asset entries are written into.
    """
    path = repo_root / "work" / "asset_splits" / str(epoch["epoch"]) / f"batch-{batch:05d}.json"
    if not path.exists():
        return ["no reviewed source/asset split"]
    try:
        split = load_json(path)
    except (OSError, ValueError) as exc:
        return [f"unreadable source/asset split: {exc}"]
    errors: list[str] = []
    entries = source_batch["entries"]
    expected = {
        "schema_version": 1, "status": "reviewed_complete", "epoch": epoch["epoch"], "batch": batch,
        "source_commit": epoch["source_commit"], "source_queue_git_commit": epoch["source_queue_git_commit"],
        "preserved_identity_entries": [
            {"entry_index": i, "uid": entries[i]["uid"], "json_path": entries[i]["json_path"]} for i in identity_indexes(entries)
        ],
    }
    errors += [f"split {key} mismatch" for key, value in expected.items() if split.get(key) != value]
    if not split.get("reviewer_id") or not split.get("approval_ref"):
        errors.append("split has no reviewer or approval reference")
    needed = {e["source_path"] for e in entries if str(e.get("source_path", "")).startswith("assets/")}
    if set(split.get("templates") or {}) != needed:
        errors.append("split template list mismatch")
    slots = {i: e for i, e in enumerate(entries) if str(e.get("source_path", "")).startswith("assets/")}
    for row in split.get("revised_targets") or []:
        index = row.get("entry_index") if isinstance(row, dict) else None
        if (index not in slots or row.get("uid") != slots[index]["uid"] or not str(row.get("target_text") or "").strip()
                or not row.get("original_target_sha256") or not row.get("reason")):
            errors.append("split revised target is invalid")
    if any(not (e.get("source_path") == "info.json" or str(e.get("source_path", "")).startswith("assets/")) for e in entries):
        errors.append("split batch mixes other sources")
    return errors


def apply_split_revisions(repo_root: Path, epoch: dict[str, Any], batch: int, result: dict[str, Any]) -> list[str]:
    """Put the split's reviewed target texts into the result before exact QA runs on it.

    Returns the revisions whose original text no longer matches, so the caller
    can hold the shard instead of merging text nobody reviewed.
    """
    split = load_json(repo_root / "work" / "asset_splits" / str(epoch["epoch"]) / f"batch-{batch:05d}.json")
    rows = {row["entry_index"]: row for row in split.get("revised_targets") or []}
    stale: list[str] = []
    for entry in result.get("entries", []):
        row = rows.get(entry.get("entry_index"))
        if row and entry.get("uid") == row["uid"]:
            digest = hashlib.sha256(str(entry.get("target_text")).encode("utf-8")).hexdigest()
            if digest == row["original_target_sha256"]:
                entry["target_text"] = row["target_text"]
            else:
                stale.append(f"split revision {row['entry_index']} does not match the submitted text")
    return stale


def aggregate(repo_root: Path, *, allow_reviewed_external_imports: bool = False) -> dict[str, Any]:
    parallel_root = repo_root / "work" / "parallel"
    localized_root = repo_root / "localized_data"
    quality_guard = TranslationQualityGuard(repo_root / "glossary")
    import_policy = load_import_policy(repo_root) if allow_reviewed_external_imports else None
    report: dict[str, Any] = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "aggregated_tasks": [],
        "skipped_already_aggregated": [],
        "pending_tasks": [],
        "held_tasks": [],
        "invalid_tasks": [],
        "requeued_invalid_tasks": [],
        "aggregated_entries": 0,
        "imported_tasks": [],
        "imported_entries": 0,
        "reviewed_external_imports_enabled": bool(import_policy and not import_policy.error),
    }
    docs: dict[Path, Any] = {}
    dirty_docs: set[Path] = set()
    staged_assets: dict[Path, dict[str, Any]] = {}
    pinned_batches: dict[tuple[str, str], Any] = {}
    applied_locators: set[tuple[str, str]] = set()
    imported_locators: set[tuple[str, str]] = set()

    if not parallel_root.exists():
        write_json(repo_root / "work" / "aggregation_report.json", report)
        return report

    markers = sorted(parallel_root.glob("*/completed/**/*.json"))
    for marker_path in markers:
        epoch_dir = marker_path.parents[2]
        epoch_path = epoch_dir / "epoch.json"
        if not epoch_path.exists():
            report["invalid_tasks"].append({"marker": str(marker_path.relative_to(repo_root)), "errors": ["epoch metadata missing"]})
            continue
        epoch = load_json(epoch_path)
        group = marker_path.parent.name
        filename = marker_path.name
        aggregated_path = epoch_dir / "aggregated" / group / filename
        if aggregated_path.exists():
            report["skipped_already_aggregated"].append(filename.removesuffix(".json"))
            continue

        result_path = epoch_dir / "results" / group / filename
        claim_path = epoch_dir / "claims" / group / filename
        try:
            marker = load_json(marker_path)
            if not isinstance(marker, dict):
                raise ValueError("completion marker must be an object")
            if not result_path.exists():
                raise ValueError("result file missing")
            result = load_json(result_path)
            if not isinstance(result, dict):
                raise ValueError("result must be an object")
        except (OSError, ValueError) as exc:
            # Never mutate a malformed or unowned artifact; report and move on.
            report["invalid_tasks"].append({"task_id": filename.removesuffix(".json"), "errors": [str(exc)]})
            continue
        try:
            claim = load_json(claim_path) if claim_path.exists() else None
        except (OSError, json.JSONDecodeError):
            claim = None
        recovered_refs = accepted_recovered_queue_refs(repo_root, epoch["source_queue_git_commit"], epoch["source_commit"])
        held = completion_hold_reasons(
            epoch=epoch, marker=marker, result=result, claim=claim,
            recovered_source_refs=recovered_refs,
        )
        import_provenance = None
        source_batch = None
        if held and import_policy is not None and held == ["missing owner claim: external import review required"]:
            admission = admit_reviewed_external_import(
                repo_root, import_policy, epoch=epoch, marker_path=marker_path,
                result_path=result_path, claim_path=claim_path, marker=marker,
                original_result=result, quality_guard=quality_guard,
                validate_result=validate_result,
            )
            if admission.error is None and admission.candidate is not None and admission.provenance is not None:
                result = admission.candidate
                source_batch = admission.source_batch
                import_provenance = admission.provenance
                held = []
            else:
                held = [*held, admission.error or "external import admission incomplete"]
        if held:
            report["held_tasks"].append({"task_id": marker.get("task_id"), "reasons": held})
            # Never quarantine/requeue/delete artifacts merely because ownership
            # or legacy coverage admission is absent. Owner may audit/import.
            continue

        try:
            batch = int(result["batch"])
            source_batch_path = epoch["source_batch_pattern"].format(batch=batch)
            if source_batch is None:
                # Shards of one batch arrive together; keep only the latest batch.
                pinned_key = (epoch["source_queue_git_commit"], source_batch_path)
                if pinned_key not in pinned_batches:
                    pinned_batches.clear()
                    pinned_batches[pinned_key] = git_show_json(repo_root, *pinned_key)
                source_batch = pinned_batches[pinned_key]
        except Exception as exc:  # noqa: BLE001 - report and leave task untouched
            report["invalid_tasks"].append({"task_id": marker.get("task_id"), "errors": [f"cannot load pinned source batch: {exc}"]})
            continue

        # Source queue tails can contain upstream pack identity metadata.
        # Never turn the translation target into the upstream pack's name or
        # description. Hold every shard of that exact batch until identity
        # entries are split by a separately reviewed source/asset migration.
        pinned_entries = source_batch.get("entries")
        preserved_identity = identity_indexes(pinned_entries)
        split_errors = reviewed_asset_split_errors(repo_root, epoch, batch, source_batch) if preserved_identity else []
        if preserved_identity and split_errors:
            report["pending_tasks"].append({
                "task_id": marker.get("task_id"),
                "reasons": ["pinned batch contains project identity metadata; explicit source/asset split required"],
            })
            continue
        stale_revisions = apply_split_revisions(repo_root, epoch, batch, result) if preserved_identity else []
        if stale_revisions:
            report["pending_tasks"].append({"task_id": marker.get("task_id"), "reasons": stale_revisions})
            continue

        operations, errors = validate_result(
            epoch=epoch,
            marker=marker,
            result=result,
            source_batch=source_batch,
            quality_guard=quality_guard,
            recovered_source_refs=recovered_refs,
        )
        if errors:
            if import_provenance is not None:
                report["held_tasks"].append({"task_id": marker.get("task_id"), "reasons": ["reviewed import failed final guard", *errors]})
                continue
            report["invalid_tasks"].append({"task_id": marker.get("task_id"), "errors": errors})
            if source_batch.get("source_commit") == epoch["source_commit"] and int(source_batch.get("batch", -1)) == batch:
                if quarantine_invalid_completion(epoch_dir, marker_path, result_path, errors):
                    report["requeued_invalid_tasks"].append(marker.get("task_id"))
            continue

        # A reviewed split keeps this project's own pack name and description.
        kept_identity = 0
        if preserved_identity:
            kept_identity = sum(op["source_path"] == "info.json" for op in operations)
            operations = [op for op in operations if op["source_path"] != "info.json"]

        locators = {
            (op["source_path"], json.dumps(op["json_path"], ensure_ascii=False, separators=(",", ":")))
            for op in operations
        } if import_policy is not None else set()
        if (import_provenance is not None and locators & applied_locators) or locators & imported_locators:
            report["held_tasks"].append({"task_id": marker.get("task_id"), "reasons": ["overlapping target with this run's reviewed external import"]})
            continue

        blocked: list[str] = []
        task_docs: dict[Path, Any] = {}
        task_staged: dict[Path, dict[str, Any]] = {}
        for op in operations:
            target_path = localized_root / op["source_path"]
            if target_path not in docs and target_path not in task_docs:
                if target_path.exists():
                    task_docs[target_path] = load_json(target_path)
                elif str(op["source_path"]).startswith("assets/"):
                    if (staged := open_asset_target(repo_root, epoch, op["source_path"])) is not None:
                        task_staged[target_path] = staged
                        task_docs[target_path] = staged["document"]
                        continue
                    blocked.append(f"source template not present for {op['source_path']}")
                else:
                    task_docs[target_path] = {}
        if preserved_identity and not blocked:
            # The template must still hold the pinned source text at every written slot.
            for op, source_text in zip(operations, (
                pinned_entries[index]["source_text"]
                for index in range(int(result["shard_start"]), int(result["shard_end_exclusive"]))
                if index not in preserved_identity
            )):
                target_path = localized_root / op["source_path"]
                typed_path, value = template_slot(docs.get(target_path, task_docs.get(target_path)), op["json_path"])
                op["json_path"] = typed_path
                if not typed_path or value != source_text:
                    blocked.append(f"template text differs from pinned source in {op['source_path']}")
        if blocked:
            report["pending_tasks"].append({"task_id": marker.get("task_id"), "reasons": sorted(set(blocked))})
            continue

        for path, document in task_docs.items():
            docs.setdefault(path, document)
        staged_assets.update(task_staged)
        for op in operations:
            target_path = localized_root / op["source_path"]
            set_json_path(docs[target_path], op["json_path"], op["target_text"])
            if target_path in staged_assets:
                pending = staged_assets[target_path]["pending"]
                if op["json_path"] in pending:
                    pending.remove(op["json_path"])
            dirty_docs.add(target_path)

        aggregated_marker = {
            "schema_version": 1,
            "epoch": epoch["epoch"],
            "task_id": marker["task_id"],
            "source_commit": epoch["source_commit"],
            "source_queue_git_commit": epoch["source_queue_git_commit"],
            "entry_count": len(operations),
            "aggregated_at": datetime.now(timezone.utc).isoformat(),
        }
        if kept_identity:
            # Resolved by the project's own info.json; the upstream text is never applied.
            aggregated_marker["entry_count"] += kept_identity
            aggregated_marker["project_identity_entries_preserved"] = kept_identity
        if import_provenance is not None:
            aggregated_marker.update({"origin": IMPORT_ORIGIN, "import_provenance": import_provenance})
            imported_locators.update(locators)
            report["imported_tasks"].append(marker["task_id"])
            report["imported_entries"] += len(operations)
        applied_locators.update(locators)
        write_json(aggregated_path, aggregated_marker)
        report["aggregated_tasks"].append(marker["task_id"])
        report["aggregated_entries"] += len(operations)

    for path in sorted(dirty_docs):
        staged = staged_assets.get(path)
        if staged is None:
            write_json(path, docs[path])
            continue
        staging_path = repo_root / STAGING_ROOT / staged["source_path"]
        if staged["pending"]:
            write_json(staging_path, staged)
        else:
            clear_untranslated_highlights(docs[path])
            write_json(path, docs[path])
            staging_path.unlink(missing_ok=True)
    report["assets_completed"] = sum(not staged["pending"] for staged in staged_assets.values())
    report["assets_staged"] = sum(bool(staged["pending"]) for staged in staged_assets.values())

    report["summary"] = {
        "completed_markers_seen": len(markers),
        "new_tasks_aggregated": len(report["aggregated_tasks"]),
        "already_aggregated": len(report["skipped_already_aggregated"]),
        "pending": len(report["pending_tasks"]),
        "held": len(report["held_tasks"]),
        "invalid": len(report["invalid_tasks"]),
        "requeued_invalid": len(report["requeued_invalid_tasks"]),
        "reviewed_external_imports": len(report["imported_tasks"]),
    }
    write_json(repo_root / "work" / "aggregation_report.json", report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and aggregate completed parallel translation shards.")
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--allow-reviewed-external-imports", action="store_true",
                        help="Manual owner-approved import only; normal scheduled aggregation never opts in.")
    args = parser.parse_args()
    report = aggregate(args.repo_root.resolve(), allow_reviewed_external_imports=args.allow_reviewed_external_imports)
    print(json.dumps(report.get("summary", report), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
