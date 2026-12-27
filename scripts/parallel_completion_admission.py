"""Shared stdlib-only admission check; aggregation and progress use one policy."""
from __future__ import annotations

from datetime import datetime
from typing import Any


def completion_hold_reasons(
    *,
    epoch: dict[str, Any],
    marker: dict[str, Any],
    result: dict[str, Any],
    claim: dict[str, Any] | None,
    recovered_source_refs: tuple[str, ...] = (),
) -> list[str]:
    """Admission, not translation QA: hold duplicate/unowned work unchanged.

    Existing aggregated markers bypass this check. An unclaimed external
    translation is not an authoritative repository worker completion; importing
    such work requires a separately verified owner/import review, never a fake
    retroactive claim. Legacy coverage must be reviewed, not added a second time.
    """
    try:
        batch = int(result["batch"])
        shard = int(result["shard"])
        first = int(epoch.get("first_parallel_batch", 1))
        legacy = {int(value) for value in epoch.get("legacy_completed_batches", [])}
    except (KeyError, TypeError, ValueError):
        return ["invalid task/epoch admission metadata"]
    if batch < first or batch in legacy:
        return ["legacy coverage overlap: retrospective review required"]
    if not isinstance(claim, dict):
        return ["missing owner claim: external import review required"]

    reasons: list[str] = []
    expected = f"batch-{batch:05d}-s{shard:02d}"
    worker = marker.get("worker_id")
    if not isinstance(worker, str) or not worker.strip() or claim.get("worker_id") != worker:
        reasons.append("completion worker does not match owner claim")
    result_worker = result.get("worker_id")
    if result_worker is not None and result_worker != worker:
        reasons.append("result worker does not match completion owner")
    if claim.get("epoch") != epoch.get("epoch") or claim.get("task_id") != expected:
        reasons.append("owner claim epoch/task mismatch")
    try:
        if int(claim.get("batch", -1)) != batch or int(claim.get("shard", -1)) != shard:
            reasons.append("owner claim batch/shard mismatch")
    except (TypeError, ValueError):
        reasons.append("owner claim batch/shard invalid")
    if claim.get("source_commit") != epoch.get("source_commit") or claim.get("source_queue_git_commit") not in (epoch.get("source_queue_git_commit"), *recovered_source_refs):
        reasons.append("owner claim source pin mismatch")
    if marker.get("claim_id") is not None and marker.get("claim_id") != claim.get("claim_id"):
        reasons.append("completion claim identity mismatch")
    if claim.get("status") not in {"active", "released", "complete"}:
        reasons.append("owner claim status invalid")
    # The durable completion is authoritative after an owner closes/releases or
    # its lease later expires, but its own marker must have been issued during
    # the recorded ownership interval. Do not manufacture missing timestamps.
    try:
        claimed = datetime.fromisoformat(str(claim["claimed_at"]).replace("Z", "+00:00"))
        expires = datetime.fromisoformat(str(claim["lease_expires_at"]).replace("Z", "+00:00"))
        completed = datetime.fromisoformat(str(marker["completed_at"]).replace("Z", "+00:00"))
        if not (claimed <= completed <= expires):
            reasons.append("completion timestamp outside owner lease")
    except (KeyError, TypeError, ValueError):
        reasons.append("missing or invalid owner lease/completion timestamp")
    return reasons
