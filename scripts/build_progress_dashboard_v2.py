#!/usr/bin/env python3
from __future__ import annotations

import math
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

try:
    import build_progress_dashboard as legacy
    from source_queue_recovery import accepted_recovered_queue_refs
    from parallel_completion_admission import completion_hold_reasons
    from reviewed_external_import import IMPORT_ORIGIN, POLICY_PATH
except ModuleNotFoundError:
    from scripts import build_progress_dashboard as legacy
    from scripts.source_queue_recovery import accepted_recovered_queue_refs
    from scripts.parallel_completion_admission import completion_hold_reasons
    from scripts.reviewed_external_import import IMPORT_ORIGIN, POLICY_PATH


_legacy_markdown = legacy.markdown
_BATCH_RE = re.compile(r"batch-(\d+)$")
_TASK_RE = re.compile(r"batch-(\d+)-s(\d+)$")


def _load(path: Path, default=None):
    return legacy.load(path, {} if default is None else default)


try:
    from scripts.source_wave_contract import actual_batch_sizes, read_spans
except ModuleNotFoundError:
    from source_wave_contract import actual_batch_sizes, read_spans


def _batch_entry_count(
    batch: int, queued: int, batch_size: int, total_batches: int,
    sizes: dict[int, int] | None = None,
) -> int:
    if sizes is not None:
        return sizes.get(batch, 0)
    if batch < 1 or batch > total_batches or batch_size <= 0:
        return 0
    if batch < total_batches:
        return batch_size
    return max(0, queued - batch_size * (total_batches - 1)) or batch_size


def _legacy_merged(root: Path, source_commit: str) -> dict[int, int]:
    out: dict[int, int] = {}
    merged_root = root / "work/merged"
    if not merged_root.exists():
        return out
    for path in merged_root.glob("batch-*.json"):
        marker = _load(path)
        if source_commit and marker.get("source_commit") not in (None, source_commit):
            continue
        if marker.get("status") not in (None, "merged"):
            continue
        try:
            batch = int(marker.get("batch"))
            count = int(marker.get("entry_count"))
        except (TypeError, ValueError):
            continue
        if batch > 0 and count > 0:
            out[batch] = count
    return out


def _legacy_completed(root: Path, source_commit: str) -> set[int]:
    found: set[int] = set()
    completion_root = root / "work/completions"
    if not completion_root.exists():
        return found
    for batch_dir in completion_root.iterdir():
        if not batch_dir.is_dir():
            continue
        match = _BATCH_RE.fullmatch(batch_dir.name)
        if not match:
            continue
        batch = int(match.group(1))
        for path in batch_dir.glob("*.json"):
            marker = _load(path)
            if source_commit and marker.get("source_commit") not in (None, source_commit):
                continue
            if marker.get("status") not in (None, "ready_to_merge", "complete", "completed"):
                continue
            found.add(batch)
            break
    return found


def _parallel_markers(root: Path, kind: str, source_commit: str, *, held: dict[tuple[int, int], int] | None = None, imported: dict[tuple[int, int], int] | None = None,
                      sizes: dict[int, int] | None = None, ranges: dict[str, tuple[int, int]] | None = None,
                      expected_task_size: int | None = None) -> dict[tuple[int, int], int]:
    found: dict[tuple[int, int], int] = {}
    parallel_root = root / "work/parallel"
    if not parallel_root.exists():
        return found
    for epoch_dir in parallel_root.iterdir():
        if not epoch_dir.is_dir():
            continue
        epoch = _load(epoch_dir / "epoch.json")
        if source_commit and epoch.get("source_commit") != source_commit:
            continue
        task_size = int(epoch.get("task_size") or 20)
        marker_root = epoch_dir / kind
        if not marker_root.exists():
            continue
        recovered_refs = accepted_recovered_queue_refs(root, str(epoch.get("source_queue_git_commit") or ""), str(epoch.get("source_commit") or ""))
        for path in marker_root.rglob("*.json"):
            marker = _load(path)
            if source_commit and marker.get("source_commit") not in (None, source_commit):
                continue
            task_id = str(marker.get("task_id") or path.stem)
            match = _TASK_RE.fullmatch(task_id)
            if not match:
                continue
            batch, shard = int(match.group(1)), int(match.group(2))
            try:
                count = int(marker.get("entry_count") or task_size)
            except (TypeError, ValueError):
                count = task_size
            if sizes is not None and ranges is not None:
                bounds = ranges.get(epoch_dir.name)
                expected_count = min(task_size, sizes.get(batch, 0) - shard * task_size)
                recorded = marker.get("entry_count", marker.get("translated_count"))
                mismatch = (bounds is None or not bounds[0] <= batch <= bounds[1]
                            or epoch.get("epoch") != epoch_dir.name or marker.get("epoch") != epoch_dir.name
                            or task_size != expected_task_size or expected_count <= 0
                            or type(recorded) is not int or recorded != expected_count)
                if mismatch:
                    if kind == "completed" and held is not None:
                        if bounds and bounds[0] <= batch <= bounds[1] and expected_count > 0:
                            held[(batch, shard)] = expected_count
                        continue
                    raise ValueError(f"marker disagrees with declared source wave/size: {path}")
                count = recorded
            if count <= 0:
                continue
            if kind == "completed" and held is not None:
                relative = path.relative_to(marker_root)
                if not (epoch_dir / "aggregated" / relative).exists():
                    result = _load(epoch_dir / "results" / relative)
                    claim = _load(epoch_dir / "claims" / relative)
                    if not isinstance(result, dict) or not result or completion_hold_reasons(
                        epoch=epoch, marker=marker, result=result,
                        claim=claim if isinstance(claim, dict) and claim else None,
                        recovered_source_refs=recovered_refs,
                    ):
                        held[(batch, shard)] = count
                        continue
            found[(batch, shard)] = count
            if kind == "aggregated" and imported is not None and marker.get("origin") == IMPORT_ORIGIN:
                provenance = marker.get("import_provenance")
                if isinstance(provenance, dict) and provenance.get("reviewed_entries") == count and provenance.get("manifest_sha256") and provenance.get("reviewer_id"):
                    imported[(batch, shard)] = count
    return found


def _fully_covered_batches(
    task_keys: set[tuple[int, int]],
    *,
    queued: int,
    batch_size: int,
    total_batches: int,
    task_size: int,
    excluded: set[int],
    sizes: dict[int, int] | None = None,
) -> set[int]:
    shards: dict[int, set[int]] = defaultdict(set)
    for batch, shard in task_keys:
        if batch not in excluded:
            shards[batch].add(shard)
    complete: set[int] = set()
    for batch, present in shards.items():
        count = _batch_entry_count(batch, queued, batch_size, total_batches, sizes)
        expected = math.ceil(count / task_size) if count else 0
        if expected and set(range(expected)).issubset(present):
            complete.add(batch)
    return complete


def translation(root: Path, now: datetime):
    p = _load(root / "work/translation_progress.json")
    total = int(p.get("source_total_entries") or 0)
    queued = int(p.get("queued_entries") or 0)
    deferred = int(p.get("deferred_entries") or 0)
    batches = int(p.get("queue_total_batches") or 0)
    batch_size = int(p.get("batch_size") or 80)
    source_commit = str(p.get("source_commit") or "")
    spans = read_spans(p)
    sizes = actual_batch_sizes(p)
    ranges = {span.epoch: (span.first_batch, span.last_batch) for span in spans} if spans else None

    state = _load(root / "work/parallel_state.json")
    epoch_path = state.get("current_epoch_metadata")
    epoch = _load(root / str(epoch_path)) if epoch_path else {}
    task_size = int(epoch.get("task_size") or 20)

    merged = _legacy_merged(root, source_commit)
    legacy_completed = _legacy_completed(root, source_commit)
    merged_batches = set(merged)
    legacy_worker_batches = merged_batches | legacy_completed

    held_tasks: dict[tuple[int, int], int] = {}
    parallel_completed = _parallel_markers(
        root, "completed", source_commit, held=held_tasks, sizes=sizes, ranges=ranges, expected_task_size=task_size,
    )
    imported_tasks: dict[tuple[int, int], int] = {}
    parallel_aggregated = _parallel_markers(
        root, "aggregated", source_commit, imported=imported_tasks, sizes=sizes, ranges=ranges, expected_task_size=task_size,
    )
    completed_tasks = {**parallel_completed, **parallel_aggregated}
    # A previously aggregated or validly admitted task beats an older held
    # completion for the same source shard across epochs.
    held_tasks = {key: count for key, count in held_tasks.items() if key not in completed_tasks}
    held_legacy_entries = sum(count for key, count in held_tasks.items() if key[0] in merged_batches)

    # A full legacy merge wins over any old/stale shard for that batch. This
    # prevents double-counting if an epoch's legacy baseline was not reconciled.
    parallel_completed = {
        key: count for key, count in completed_tasks.items() if key[0] not in merged_batches
    }
    parallel_aggregated = {
        key: count for key, count in parallel_aggregated.items() if key[0] not in merged_batches
    }

    imported_tasks = {key: count for key, count in imported_tasks.items() if key in parallel_aggregated}
    import_policy = _load(root / POLICY_PATH)
    approval_records = import_policy.get("approved_manifests") if isinstance(import_policy, dict) and import_policy.get("enabled") is True else []
    approval_records = len(approval_records) if isinstance(approval_records, list) else 0
    canonical_entries = sum(merged.values()) + sum(parallel_aggregated.values())
    pending_legacy_batches = legacy_worker_batches - merged_batches
    pending_legacy_entries = sum(
        _batch_entry_count(batch, queued, batch_size, batches, sizes) for batch in pending_legacy_batches
    )
    worker_entries = (
        sum(merged.values())
        + pending_legacy_entries
        + sum(parallel_completed.values())
    )
    canonical_entries = min(queued, canonical_entries)
    worker_entries = min(queued, worker_entries)

    parallel_worker_full = _fully_covered_batches(
        set(parallel_completed), queued=queued, batch_size=batch_size,
        total_batches=batches, task_size=task_size, excluded=merged_batches, sizes=sizes,
    )
    parallel_merged_full = _fully_covered_batches(
        set(parallel_aggregated), queued=queued, batch_size=batch_size,
        total_batches=batches, task_size=task_size, excluded=merged_batches, sizes=sizes,
    )
    worker_batches = legacy_worker_batches | parallel_worker_full
    canonical_batches = merged_batches | parallel_merged_full

    warnings: list[str] = []
    metadata_done = int(p.get("translated_entries") or 0)
    if metadata_done != canonical_entries:
        warnings.append(
            f"translation_progress.translated_entries={metadata_done} differs from artifact-derived canonical_entries={canonical_entries}"
        )
    first_parallel = int(epoch.get("first_parallel_batch") or 1)
    explicit_legacy = {int(x) for x in (epoch.get("legacy_completed_batches") or [])}
    comparable_merged = merged_batches
    epoch_start = 1
    if epoch and sizes is not None:
        active = next((span for span in spans or () if span.epoch == epoch.get("epoch")), None)
        if active is None or not active.first_batch <= first_parallel <= active.last_batch + 1:
            raise ValueError("active epoch not aligned with global wave spans")
        epoch_start = active.first_batch
        comparable_merged = {batch for batch in merged_batches if active.first_batch <= batch <= active.last_batch}
    effective_epoch_legacy = set(range(epoch_start, max(first_parallel, epoch_start))) | explicit_legacy
    if epoch and effective_epoch_legacy != comparable_merged:
        missing = sorted(comparable_merged - effective_epoch_legacy)
        stale = sorted(effective_epoch_legacy - comparable_merged)
        warnings.append(
            "parallel epoch legacy baseline differs from work/merged"
            f" (missing={missing[:8]}, stale={stale[:8]})"
        )

    return {
        "source_total_entries": total,
        "queued_entries": queued,
        "deferred_entries": deferred,
        "translated_entries": canonical_entries,
        "worker_completed_entries": worker_entries,
        "remaining_queue_entries": max(queued - canonical_entries, 0),
        "raw_percent": legacy.percent(canonical_entries, total),
        "queue_percent": legacy.percent(canonical_entries, queued),
        "batches_total": batches,
        "batches_translated": len(canonical_batches),
        "batches_worker_completed": len(worker_batches),
        "batches_pending_merge": len(worker_batches - canonical_batches),
        "worker_percent": legacy.percent(worker_entries, queued),
        "estimated_worker_entries": worker_entries,
        "batches_reviewed": len(p.get("reviewed_batches") or []),
        "batches_qa": len(p.get("qa_passed_batches") or []),
        "claims": legacy.claims(root / "work/claims", now),
        "progress_source": "artifact_reconciliation_v2",
        "metadata_translated_entries": metadata_done,
        "legacy_merged_batches": len(merged_batches),
        "legacy_completed_unmerged_batches": len(pending_legacy_batches),
        "parallel_tasks_completed": len(parallel_completed),
        "parallel_tasks_aggregated": len(parallel_aggregated),
        "parallel_tasks_pending_merge": len(set(parallel_completed) - set(parallel_aggregated)),
        "parallel_tasks_held": len(held_tasks),
        "parallel_entries_held": sum(held_tasks.values()),
        "parallel_held_legacy_entries": held_legacy_entries,
        "parallel_imported_tasks": len(imported_tasks),
        "parallel_imported_entries": sum(imported_tasks.values()),
        "external_import_approval_records": approval_records,
        "warnings": warnings,
    }


def markdown(data):
    text = _legacy_markdown(data)
    translation_data = data.get("translation", {})
    warnings = list(translation_data.get("warnings") or [])
    if translation_data.get("parallel_tasks_held"):
        warnings.append(f"{translation_data['parallel_tasks_held']:,} unadmitted shards ({translation_data['parallel_entries_held']:,} candidate entries) held outside worker/canonical progress")
    if not warnings:
        return text
    block = "\n> ⚠️ Progress reconciliation: " + " | ".join(warnings) + "\n"
    return text.replace("\n## Canonical / phát hành\n", block + "\n## Canonical / phát hành\n", 1)


legacy.translation = translation
legacy.markdown = markdown


if __name__ == "__main__":
    legacy.main()
