"""Fail-closed admission for separately owner-approved external review imports.

No claim is manufactured. The normal aggregator never opts into this path.
Even an enabled committed policy requires an explicit manual invocation,
per-task owner approval, exact immutable provenance and complete semantic
review of a separate candidate. Original worker artifacts are never changed.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import Any, Callable


POLICY_PATH = "work/external_import_policy.json"
IMPORT_ORIGIN = "reviewed_external_import"
_GLOBAL_CONTEXT_PATHS = ("GAME_CONTEXT.md", "TRANSLATION_REVIEW.md")
_HEX40 = re.compile(r"[0-9a-f]{40}\Z")
_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_EPOCH = re.compile(r"[A-Za-z0-9_-]+\Z")


class ImportRejected(ValueError):
    pass


@dataclass(frozen=True)
class ImportPolicy:
    head: str
    glossary_tree: str
    guard_source_tree: str
    global_context_blobs: dict[str, str]
    approvals: dict[tuple[str, str], dict[str, Any]]
    error: str | None = None


@dataclass(frozen=True)
class ImportAdmission:
    candidate: dict[str, Any] | None = None
    source_batch: dict[str, Any] | None = None
    provenance: dict[str, Any] | None = None
    error: str | None = None


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise ImportRejected(reason)


def _digest(raw: bytes) -> str:
    # Checkout LF/CRLF EOL only; escaped runtime newline bytes remain exact.
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def _text_digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _is_hex(value: Any, pat: re.Pattern[str]) -> bool:
    return isinstance(value, str) and pat.fullmatch(value) is not None


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True).stdout


def _oid(root: Path, ref: str, rel: str | None = None) -> str:
    return _git(root, "rev-parse", ref if rel is None else f"{ref}:{rel}").decode("ascii").strip()


def _relative(root: Path, path: Path) -> str:
    root = root.resolve()
    _require(not path.is_symlink() and path.resolve().is_relative_to(root),
             "import path is not a regular in-repository file")
    return path.resolve().relative_to(root).as_posix()


def _committed_raw(root: Path, head: str, rel: str) -> tuple[bytes, str]:
    path = root / rel
    _require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),
             f"missing or unsafe committed import file: {rel}")
    blob = _oid(root, head, rel)
    raw = _git(root, "show", f"{head}:{rel}")
    _require(path.read_bytes().replace(b"\r\n", b"\n") == raw.replace(b"\r\n", b"\n"),
             f"working import file differs from committed bytes: {rel}")
    return raw, blob


def _object(raw: bytes, label: str) -> dict[str, Any]:
    value = json.loads(raw)
    _require(isinstance(value, dict), f"{label} must be a JSON object")
    return value


def load_import_policy(root: Path) -> ImportPolicy:
    """Only called when an authorized manual aggregator explicitly opts in."""
    try:
        head = _oid(root, "HEAD")
        raw, _ = _committed_raw(root, head, POLICY_PATH)
        policy = _object(raw, "external import policy")
        _require(policy.get("schema_version") == 1 and policy.get("enabled") is True,
                 "external import policy disabled")
        records = policy.get("approved_manifests")
        _require(isinstance(records, list), "invalid owner approval registry")
        approvals: dict[tuple[str, str], dict[str, Any]] = {}
        for record in records:
            _require(isinstance(record, dict), "invalid owner approval record")
            epoch, task = record.get("epoch"), record.get("task_id")
            _require(isinstance(epoch, str) and bool(_EPOCH.fullmatch(epoch)) and
                     isinstance(task, str) and bool(re.fullmatch(r"batch-\d{5}-s\d{2}", task)),
                     "invalid owner approval task identity")
            _require((epoch, task) not in approvals, "duplicate owner approval for task")
            _require(record.get("approved_by") == "repository_owner" and
                     isinstance(record.get("approval_ref"), str) and bool(record["approval_ref"].strip()),
                     "missing explicit owner approval record")
            _require(_is_hex(record.get("manifest_sha256"), _HEX64),
                     "invalid owner-approved manifest digest")
            for key in ("reviewer_id", "origin_worker_id"):
                _require(isinstance(record.get(key), str) and bool(record[key].strip()), "missing approval identity")
            _require(record["reviewer_id"].strip().casefold() != record["origin_worker_id"].strip().casefold(),
                     "external producer cannot approve its own semantic review")
            at = datetime.fromisoformat(str(record["approved_at"]).replace("Z", "+00:00"))
            _require(at.tzinfo is not None and at <= datetime.now(timezone.utc), "invalid owner approval time")
            approvals[(epoch, task)] = record
        # Uncommitted policy changes must not make an older approval valid.
        _require(not _git(root, "status", "--porcelain", "--untracked-files=all", "--",
                          "glossary", "src", *_GLOBAL_CONTEXT_PATHS).strip(),
                 "current glossary, guard source and global review context must be committed for external import")
        context_blobs = {path: _oid(root, head, path) for path in _GLOBAL_CONTEXT_PATHS}
        return ImportPolicy(head, _oid(root, head, "glossary"), _oid(root, head, "src"), context_blobs, approvals)
    except (ImportRejected, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        return ImportPolicy("", "", "", {}, {}, str(exc))


def _same_original(root: Path, head: str, snapshot: str, path: Path,
                   provenance: Any, expected_object: dict[str, Any], label: str) -> None:
    rel = _relative(root, path)
    _require(isinstance(provenance, dict) and provenance.get("path") == rel and
             _is_hex(provenance.get("git_blob"), _HEX40), f"invalid original {label} provenance")
    raw, blob = _committed_raw(root, head, rel)
    _require(blob == provenance["git_blob"] == _oid(root, snapshot, rel),
             f"original {label} Git blob changed")
    _require(_object(raw, label) == expected_object, f"original {label} object mismatch")


def _current_target(root: Path, entry: dict[str, Any], documents: dict[str, Any]) -> str | None:
    rel = entry.get("source_path")
    _require(isinstance(rel, str) and bool(rel) and "\\" not in rel and ":" not in rel,
             "unsafe target source path")
    p = PurePosixPath(rel)
    _require(not p.is_absolute() and ".." not in p.parts and "." not in p.parts,
             "unsafe target source path")
    target_root = (root / "localized_data").resolve()
    path = root / "localized_data" / rel
    _require(not path.is_symlink() and path.resolve().is_relative_to(target_root), "unsafe target document")
    if rel not in documents:
        documents[rel] = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    value = documents[rel]
    json_path = entry.get("json_path")
    _require(isinstance(json_path, list) and bool(json_path), "invalid target JSON path")
    if value is None and not path.exists():
        return None
    for key in json_path:
        if isinstance(value, dict):
            if str(key) not in value:
                return None
            value = value[str(key)]
        elif isinstance(value, list):
            try:
                index = int(key)
            except (TypeError, ValueError) as exc:
                raise ImportRejected("invalid target array index") from exc
            _require(index >= 0, "invalid negative target array index")
            if index >= len(value):
                return None
            value = value[index]
        else:
            raise ImportRejected("existing target path has incompatible container")
    _require(value is None or isinstance(value, str), "existing target is not a string")
    return value


def _no_other_coverage(root: Path, epoch: dict[str, Any], batch: int, group: str, filename: str) -> None:
    legacy_path = root / "work/merged" / f"batch-{batch:05d}.json"
    if legacy_path.exists() or legacy_path.is_symlink():
        _require(not legacy_path.is_symlink() and legacy_path.resolve().is_relative_to(root.resolve()), "unsafe legacy coverage marker")
        legacy = _object(legacy_path.read_bytes(), "legacy coverage marker")
        _require(legacy.get("source_commit") not in (None, epoch["source_commit"]),
                 "legacy task record: retrospective review required")
    for kind in ("aggregated", "claims"):
        for path in (root / "work/parallel").glob(f"*/{kind}/{group}/{filename}"):
            other_epoch = _object((path.parents[2] / "epoch.json").read_bytes(), "other epoch")
            _require(other_epoch.get("source_commit") != epoch["source_commit"],
                     f"existing {kind} record for source task prevents external import")


def admit_reviewed_external_import(
    root: Path, policy: ImportPolicy, *, epoch: dict[str, Any], marker_path: Path,
    result_path: Path, claim_path: Path, marker: dict[str, Any], original_result: dict[str, Any],
    quality_guard: Any, validate_result: Callable[..., tuple[list[dict[str, Any]], list[str]]],
    recovered_source_refs: tuple[str, ...] = (),
) -> ImportAdmission:
    """Read-only verifier; never applies translations or changes source artifacts."""
    try:
        _require(policy.error is None, policy.error or "external import policy unavailable")
        name = epoch.get("epoch")
        _require(isinstance(name, str) and bool(_EPOCH.fullmatch(name)), "invalid external import epoch")
        batch, shard = original_result.get("batch"), original_result.get("shard")
        _require(type(batch) is int and type(shard) is int and batch >= 1 and shard >= 0, "invalid task identity")
        task = f"batch-{batch:05d}-s{shard:02d}"
        group, filename = f"b{batch // 100:04d}", f"{task}.json"
        _require(marker_path.parent.name == result_path.parent.name == claim_path.parent.name == group and
                 marker_path.name == result_path.name == claim_path.name == filename, "external task path mismatch")
        _require(marker.get("task_id") == original_result.get("task_id") == task, "external task metadata mismatch")
        _require(marker.get("epoch") == original_result.get("epoch") == name, "external epoch metadata mismatch")
        # No existing claim record, even released/expired/corrupt/foreign.
        _require(not claim_path.exists() and not claim_path.is_symlink(), "existing claim prevents external import")
        legacy = {int(v) for v in epoch.get("legacy_completed_batches", [])}
        _require(batch >= int(epoch.get("first_parallel_batch", 1)) and batch not in legacy,
                 "legacy coverage overlap: retrospective review required")
        approval = policy.approvals.get((name, task))
        _require(isinstance(approval, dict), "no owner-approved manifest for this task")
        _no_other_coverage(root, epoch, batch, group, filename)
        _require(_oid(root, "HEAD") == policy.head, "repository changed during external admission")
        worker = marker.get("worker_id")
        _require(isinstance(worker, str) and bool(worker.strip()) and worker == approval["origin_worker_id"],
                 "external producer identity mismatch")
        prefix = f"work/external_imports/{name}/{group}/{task}"
        manifest_path, candidate_path = f"{prefix}/manifest.json", f"{prefix}/candidate.json"
        mraw, _ = _committed_raw(root, policy.head, manifest_path)
        _require(_digest(mraw) == approval["manifest_sha256"], "owner-approved manifest digest mismatch")
        manifest = _object(mraw, "external import manifest")
        _require(manifest.get("schema_version") == 1 and manifest.get("import_allowed") is True and
                 manifest.get("status") == "reviewed_complete" and manifest.get("approver") == "repository_owner",
                 "manifest is not explicitly owner approved")
        _require(manifest.get("epoch") == name and manifest.get("task_id") == task and
                 manifest.get("origin_worker_id") == worker and manifest.get("reviewer_id") == approval["reviewer_id"] and
                 manifest.get("approval_ref") == approval["approval_ref"], "manifest approval identity mismatch")
        snapshot, source_pin, source_commit = manifest.get("snapshot"), manifest.get("source_pin"), manifest.get("source_commit")
        _require(_is_hex(snapshot, _HEX40) and _is_hex(source_pin, _HEX40) and
                 source_pin == epoch["source_queue_git_commit"] and source_commit == epoch["source_commit"],
                 "external manifest source pin obsolete or invalid")
        _require(marker.get("source_queue_git_commit") == original_result.get("source_queue_git_commit") == source_pin and
                 marker.get("source_commit") == original_result.get("source_commit") == source_commit,
                 "original external result source pin mismatch")
        _same_original(root, policy.head, snapshot, marker_path, manifest.get("original_marker"), marker, "marker")
        _same_original(root, policy.head, snapshot, result_path, manifest.get("original_result"), original_result, "result")
        reviewed_snapshot = manifest.get("policy_snapshot")
        _require(_is_hex(reviewed_snapshot, _HEX40) and _is_hex(manifest.get("glossary_tree"), _HEX40) and
                 manifest["glossary_tree"] == policy.glossary_tree == _oid(root, reviewed_snapshot, "glossary"),
                 "external semantic review glossary policy obsolete")
        _require(manifest.get("guard_source_tree") == policy.guard_source_tree == _oid(root, reviewed_snapshot, "src"),
                 "external semantic review guard source obsolete")
        reviewed_context = {path: _oid(root, reviewed_snapshot, path) for path in _GLOBAL_CONTEXT_PATHS}
        _require(manifest.get("global_context_blobs") == policy.global_context_blobs == reviewed_context,
                 "external semantic review global context obsolete")
        source_path = f"work/source_batches/batch-{batch:05d}.json"
        _require(epoch["source_batch_pattern"].format(batch=batch) == source_path, "external source batch path mismatch")
        smeta = manifest.get("source_batch")
        _require(isinstance(smeta, dict) and smeta.get("path") == source_path and
                 _is_hex(smeta.get("git_blob"), _HEX40) and smeta["git_blob"] == _oid(root, source_pin, source_path),
                 "external pinned source batch blob mismatch")
        source_batch = _object(_git(root, "show", f"{source_pin}:{source_path}"), "pinned source batch")
        craw, _ = _committed_raw(root, policy.head, candidate_path)
        _require(_is_hex(manifest.get("candidate_result_sha256"), _HEX64) and
                 manifest["candidate_result_sha256"] == _digest(craw), "external candidate digest mismatch")
        candidate = _object(craw, "reviewed candidate")
        _require(candidate.get("worker_id") == original_result.get("worker_id"),
                 "candidate cannot manufacture worker ownership")
        for key in ("epoch", "task_id", "batch", "shard", "source_commit", "source_queue_git_commit"):
            _require(candidate.get(key) == original_result.get(key), "candidate source/task identity mismatch")
        # Verify original structure/identity even if its target terminology is
        # stale. The corrected candidate must pass the full actual guard.
        _, original_errors = validate_result(epoch=epoch, marker=marker, result=original_result,
                                             source_batch=source_batch, quality_guard=None, recovered_source_refs=())
        _require(not original_errors, "original external schema/source/structure invalid: " + "; ".join(original_errors[:3]))
        ops, errors = validate_result(epoch=epoch, marker=marker, result=candidate,
                                      source_batch=source_batch, quality_guard=quality_guard, recovered_source_refs=())
        _require(not errors, "reviewed external candidate failed current guard: " + "; ".join(errors[:3]))
        old_by_idx = {e["entry_index"]: e for e in original_result["entries"]}
        new_by_idx = {e["entry_index"]: e for e in candidate["entries"]}
        decisions = manifest.get("review_decisions")
        _require(isinstance(decisions, list) and len(decisions) == len(ops) == len(old_by_idx) == len(new_by_idx),
                 "incomplete external semantic review decision set")
        seen: set[int] = set()
        seen_uids: set[str] = set()
        seen_locs: set[tuple[str, str]] = set()
        documents: dict[str, Any] = {}
        reviewed_path = root / "work/translation_review/reviewed_index.json"
        reviewed = _object(reviewed_path.read_bytes(), "reviewed index").get("entries", {}) if reviewed_path.exists() else {}
        _require(isinstance(reviewed, dict), "invalid current reviewed index")
        for decision in decisions:
            _require(isinstance(decision, dict) and type(decision.get("entry_index")) is int,
                     "invalid external semantic review decision")
            idx = decision["entry_index"]
            _require(idx not in seen and idx in old_by_idx and idx in new_by_idx, "duplicate/unassigned external review index")
            seen.add(idx);old=old_by_idx[idx];new=new_by_idx[idx];uid=new.get("uid")
            _require(isinstance(uid, str) and uid not in seen_uids and decision.get("uid") == old.get("uid") == uid and
                     decision.get("source_fingerprint") == old.get("source_fingerprint") == new.get("source_fingerprint"),
                     "external semantic source identity mismatch")
            seen_uids.add(uid)
            _require(uid not in reviewed, "already reviewed source requires retrospective review")
            locator = (new["source_path"], json.dumps(new["json_path"], ensure_ascii=False, separators=(",", ":")))
            _require(locator not in seen_locs, "duplicate external target locator")
            seen_locs.add(locator)
            ot, nt = old["target_text"], new["target_text"]
            _require(decision.get("original_target_sha256") == _text_digest(ot) and
                     decision.get("candidate_target_sha256") == _text_digest(nt), "external review target digest mismatch")
            action = decision.get("semantic_decision")
            _require(action in ("keep", "revise") and (ot == nt if action == "keep" else ot != nt) and
                     isinstance(decision.get("reason"), str) and bool(decision["reason"].strip()),
                     "external review must have explicit complete keep/revise decisions")
            current = _current_target(root, new, documents)
            _require(current in (None, "", new["source_text"]), "existing translated target requires retrospective review")
            _require("current_target_sha256" in decision and decision["current_target_sha256"] ==
                     (_text_digest(current) if current is not None else None),
                     "external review current target baseline mismatch")
        _require(seen == set(old_by_idx) == set(new_by_idx), "external review does not cover exact source shard")
        provenance = {
            "origin_worker_id": worker, "reviewer_id": manifest["reviewer_id"],
            "owner_approval_ref": approval["approval_ref"], "snapshot": snapshot,
            "manifest_path": manifest_path, "manifest_sha256": approval["manifest_sha256"],
            "candidate_path": candidate_path, "candidate_result_sha256": manifest["candidate_result_sha256"],
            "original_marker_git_blob": manifest["original_marker"]["git_blob"],
            "original_result_git_blob": manifest["original_result"]["git_blob"],
            "source_batch_git_blob": smeta["git_blob"], "glossary_tree": policy.glossary_tree,
            "guard_source_tree": policy.guard_source_tree, "global_context_blobs": policy.global_context_blobs,
            "reviewed_entries": len(seen),
        }
        return ImportAdmission(candidate, source_batch, provenance)
    except (ImportRejected, OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, subprocess.SubprocessError) as exc:
        return ImportAdmission(error=str(exc))
