"""Read-only exact retired/active source slices for a full-corpus review planner."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
import re
from typing import Any, Iterator

from hachimi_tl_vi.parallel import task_group, task_id, task_slice
from scripts.aggregate_parallel_results import git_show_json
from scripts.source_queue_recovery import resolve_restored_queue_ref
from scripts.sync_hachimi_source import canonical, make_record

LEGACY_PATTERN = "work/source_batches/batch-{batch:05d}.json"
TASK = re.compile(r"batch-(\d+)-s(\d+)")
PIN = re.compile(r"[0-9a-f]{40}")


@dataclass(frozen=True)
class ReviewSource:
    epoch: str
    batch: int
    shard: int | None
    entry_index: int
    source_queue_ref: str
    record: dict[str, Any]


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"invalid source coverage metadata: {path}")
    return value


def _safe_relative(value: str) -> None:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or chr(92) in value:
        raise ValueError("unsafe source coverage locator")


def iter_review_source_records(
    root: Path, source_commit: str, *, allowed_batches: set[int] | None = None,
) -> Iterator[ReviewSource]:
    """Yield a unique locator/UID stream from canonical receipts under one pinned source.

    This does not translate, promote, or edit review state. Source data is read
    from the exact receipt's queue revision, never a mutable branch name.
    """
    seen = {}
    seen_batches = {}
    active_batch_cache: dict[tuple[str, str], dict[str, Any]] = {}

    def batch_document(ref: str, path: str):
        _safe_relative(path)
        if not PIN.fullmatch(ref):
            raise ValueError("source queue reference must be an exact commit SHA")
        # Shards for a batch are contiguous in the walk. Bound source text in
        # memory; UID/fingerprint dedup remains independent of the document cache.
        if len(active_batch_cache) >= 32 and (ref, path) not in active_batch_cache:
            active_batch_cache.clear()
        cache_key = (ref, path)
        if cache_key not in active_batch_cache:
            active_batch_cache[cache_key] = git_show_json(root, ref, path)
        return active_batch_cache[cache_key]

    def emit(epoch, batch, shard, ref, original, start, end, count):
        if (original["batch"] != batch or original["source_commit"] != source_commit
                or type(count) is not int or not start < end or end - start != count
                or end > len(original["entries"])):
            raise ValueError("source batch or canonical receipt cardinality disagrees")
        for index in range(start, end):
            row = original["entries"][index]
            rel, path = row["source_path"], row["json_path"]
            _safe_relative(rel)
            rebuilt = make_record(rel=rel, path=path, source_text=row["source_text"],
                                  kind=row["kind"], source_commit=source_commit)
            if not path or row["uid"] != rebuilt["uid"] or row["source_fingerprint"] != rebuilt["source_fingerprint"]:
                raise ValueError("source locator / UID / text fingerprint disagrees")
            signature = (rel, canonical(path), row["source_fingerprint"])
            prior = seen.get(row["uid"])
            if prior is not None:
                if prior != signature:
                    raise ValueError("a source UID has conflicting coverage")
                continue
            seen[row["uid"]] = signature
            yield ReviewSource(epoch, batch, shard, index, ref, row)

    for path in sorted((root / "work/merged").glob("batch-*.json")):
        marker = _load(path)
        if marker.get("source_commit") != source_commit or marker.get("status") != "merged":
            continue
        batch = int(marker["batch"])
        if path.name != f"batch-{batch:05d}.json":
            raise ValueError("legacy source marker filename disagrees")
        if allowed_batches is not None and batch not in allowed_batches:
            continue
        ref = resolve_restored_queue_ref(root, marker["source_batch_ref"], source_commit)
        original = batch_document(ref, LEGACY_PATTERN.format(batch=batch))
        yield from emit("legacy", batch, None, ref, original, 0, len(original["entries"]), marker["entry_count"])

    for epoch_dir in sorted((root / "work/parallel").glob("*")):
        epoch_path = epoch_dir / "epoch.json"
        if not epoch_path.is_file():
            continue
        epoch = _load(epoch_path)
        if epoch.get("source_commit") != source_commit:
            continue
        if epoch["epoch"] != epoch_dir.name:
            raise ValueError("parallel epoch directory/identity disagrees")
        for path in sorted((epoch_dir / "aggregated").glob("*/batch-*.json")):
            match = TASK.fullmatch(path.stem)
            if match is None:
                raise ValueError("invalid aggregated task filename")
            batch, shard = map(int, match.groups())
            if allowed_batches is not None and batch not in allowed_batches:
                continue
            marker = _load(path)
            if (marker["source_commit"] != source_commit or marker["epoch"] != epoch["epoch"]
                    or marker["task_id"] != task_id(batch, shard) or path.parent.name != task_group(batch)
                    or not int(epoch["first_parallel_batch"]) <= batch <= int(epoch["queue_total_batches"])
                    or batch in epoch.get("legacy_completed_batches", [])):
                raise ValueError("parallel source epoch / task / range disagrees")
            ref = resolve_restored_queue_ref(root, marker["source_queue_git_commit"], source_commit)
            if ref != epoch["source_queue_git_commit"]:
                raise ValueError("parallel source queue pin disagrees")
            prior_epoch = seen_batches.setdefault(batch, epoch["epoch"])
            if prior_epoch != epoch["epoch"]:
                raise ValueError("globally conflicting batch/shard IDs across source waves")
            original = batch_document(ref, epoch["source_batch_pattern"].format(batch=batch))
            start, end = task_slice(len(original["entries"]), shard, int(epoch["task_size"]))
            yield from emit(epoch["epoch"], batch, shard, ref, original, start, end, marker["entry_count"])
