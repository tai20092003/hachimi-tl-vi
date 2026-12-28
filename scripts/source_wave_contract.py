"""Explicit, immutable global batch numbering for a pinned multi-wave corpus."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def _positive(value: Any, name: str) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


@dataclass(frozen=True)
class WaveSpan:
    epoch: str
    first_batch: int
    last_batch: int
    last_batch_entries: int

    def sizes(self, capacity: int) -> dict[int, int]:
        return {batch: self.last_batch_entries if batch == self.last_batch else capacity
                for batch in range(self.first_batch, self.last_batch + 1)}


def read_spans(progress: dict[str, Any]) -> tuple[WaveSpan, ...] | None:
    """Validate optional opt-in metadata; absence preserves single-wave behavior."""
    if "source_wave_spans" not in progress:
        return None
    raw = progress["source_wave_spans"]
    capacity = _positive(progress.get("batch_size"), "batch_size")
    limit = _positive(progress.get("queue_total_batches"), "queue_total_batches")
    queued = _positive(progress.get("queued_entries"), "queued_entries")
    if not isinstance(raw, list) or not raw:
        raise ValueError("source_wave_spans must be a nonempty list")
    seen = set()
    spans = []
    next_batch = 1
    total = 0
    for row in raw:
        if not isinstance(row, dict):
            raise ValueError("source_wave_spans entry must be an object")
        epoch = row.get("epoch")
        if not isinstance(epoch, str) or not epoch.strip() or epoch in seen:
            raise ValueError("each source wave requires a distinct epoch")
        first = _positive(row.get("first_batch"), "first_batch")
        last = _positive(row.get("last_batch"), "last_batch")
        tail = _positive(row.get("last_batch_entries"), "last_batch_entries")
        if first != next_batch or not first <= last <= limit or tail > capacity:
            raise ValueError("source wave allocations overlap, have a gap, or have an invalid tail")
        spans.append(WaveSpan(epoch, first, last, tail))
        total += (last - first) * capacity + tail
        seen.add(epoch)
        next_batch = last + 1
    if next_batch != limit + 1 or total != queued:
        raise ValueError("source_wave_spans disagree with cumulative queue counts")
    return tuple(spans)


def actual_batch_sizes(progress: dict[str, Any]) -> dict[int, int] | None:
    spans = read_spans(progress)
    if spans is None:
        return None
    return {batch: size for span in spans for batch, size in span.sizes(progress["batch_size"]).items()}


def append_wave_metadata(
    progress: dict[str, Any], *, first_epoch: str, new_epoch: str, entry_count: int,
) -> dict[str, Any]:
    """Return projected metadata only; never create files or switch an epoch."""
    amount = _positive(entry_count, "entry_count")
    capacity = _positive(progress.get("batch_size"), "batch_size")
    previous = _positive(progress.get("queued_entries"), "queued_entries")
    first = _positive(progress.get("queue_total_batches"), "queue_total_batches") + 1
    remaining = _positive(progress.get("deferred_entries"), "deferred_entries")
    corpus_total = _positive(progress.get("source_total_entries"), "source_total_entries")
    if previous + remaining != corpus_total or amount > remaining:
        raise ValueError("wave allocation must remain inside the unchanged pinned source corpus")
    spans = read_spans(progress)
    if spans is None:
        tail = previous - (first - 2) * capacity
        if not 1 <= tail <= capacity:
            raise ValueError("first-wave counts cannot establish its exact last batch size")
        spans = (WaveSpan(first_epoch, 1, first - 1, tail),)
    batches = (amount + capacity - 1) // capacity
    post = {
        **progress,
        "queued_entries": previous + amount,
        "deferred_entries": remaining - amount,
        "queue_total_batches": first + batches - 1,
        "source_wave_spans": [
            vars(span) for span in (*spans, WaveSpan(new_epoch, first, first + batches - 1,
                                                   amount - (batches - 1) * capacity))
        ],
    }
    read_spans(post)
    return post
