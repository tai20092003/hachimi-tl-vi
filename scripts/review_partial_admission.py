"""Stdlib-only validation of explicit per-item review merge admission markers."""
from __future__ import annotations

import hashlib
from collections import Counter
from typing import Any


_PARTIAL_FIELDS = {"partial_merge", "admitted_uids", "skipped_uids", "original_item_count", "admitted_revision_uids", "admitted_actions", "result_sha256", "result_digest_mode"}
_SKIP_REASONS = {"item_scoped_context_changed", "source_bridge_context_changed", "current_fingerprint_changed"}


def result_digest(raw: bytes) -> str:
    """Hash JSON bytes with only checkout newline normalization (LF/CRLF).

    Escaped runtime newlines and every other byte remain exact. A Windows
    checkout and the Actions Linux checkout must agree on result identity.
    """
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def partial_admitted_uids(marker: dict[str, Any], assigned_uids: set[str], *, result_sha256: str | None = None, result: dict[str, Any] | None = None) -> set[str] | None:
    """None means a legacy/full merge; malformed partial marker fails closed.

    A review completion can contain revisions which were not actually applied.
    Every consumer of a partial merge must honor its explicit admitted set,
    not infer acceptance from submitted decisions or from the marker's status.
    """
    if not (_PARTIAL_FIELDS & marker.keys()):
        return None
    if marker.get("partial_merge") is not True or marker.get("status") != "merged":
        raise ValueError("invalid partial review merge status")
    admitted = marker.get("admitted_uids")
    skipped = marker.get("skipped_uids")
    if not isinstance(admitted, list) or not admitted or not all(isinstance(x, str) and x for x in admitted):
        raise ValueError("invalid partial admitted UIDs")
    if not isinstance(skipped, list) or not skipped or not all(
        isinstance(x, dict) and isinstance(x.get("uid"), str) and x["uid"] and isinstance(x.get("reason"), str) and x["reason"] in _SKIP_REASONS
        for x in skipped
    ):
        raise ValueError("invalid partial skipped UIDs")
    admitted_set = set(admitted)
    skipped_set = {x["uid"] for x in skipped}
    if len(admitted_set) != len(admitted) or len(skipped_set) != len(skipped):
        raise ValueError("duplicate partial UID")
    if admitted_set & skipped_set or admitted_set | skipped_set != assigned_uids:
        raise ValueError("partial review UID partition mismatch")
    if marker.get("original_item_count") != len(assigned_uids):
        raise ValueError("partial original item count mismatch")
    counts = marker.get("counts")
    if not isinstance(counts, dict) or not set(counts) <= {"keep", "revise", "defer"} or any(
        type(value) is not int or value < 0 for value in counts.values()
    ) or sum(counts.values()) != len(admitted_set):
        raise ValueError("partial admitted action counts mismatch")
    if marker.get("gate_resolved_items") != counts.get("keep", 0) + counts.get("revise", 0):
        raise ValueError("partial resolved item count mismatch")
    if marker.get("deferred_items") != counts.get("defer", 0):
        raise ValueError("partial deferred item count mismatch")
    actions = marker.get("admitted_actions")
    if not isinstance(actions, dict) or set(actions) != admitted_set or any(
        action not in ("keep", "revise", "defer") for action in actions.values()
    ) or Counter(actions.values()) != Counter(counts):
        raise ValueError("partial admitted action map mismatch")
    revisions = marker.get("admitted_revision_uids")
    if not isinstance(revisions, list) or not all(isinstance(x, str) and x in admitted_set for x in revisions) or len(set(revisions)) != len(revisions) or set(revisions) != {uid for uid, action in actions.items() if action == "revise"}:
        raise ValueError("partial admitted revision UIDs mismatch")
    if marker.get("result_digest_mode") != "lf_normalized_json" or not isinstance(result_sha256, str) or len(result_sha256) != 64 or any(x not in "0123456789abcdef" for x in result_sha256) or marker.get("result_sha256") != result_sha256:
        raise ValueError("partial result digest mismatch")
    auto = marker.get("auto_deferred", [])
    if not isinstance(auto, list) or any(not isinstance(x, dict) or not isinstance(x.get("uid"), str) or x["uid"] not in admitted_set for x in auto):
        raise ValueError("partial auto-defer outside admitted UIDs")
    auto_uids = {x["uid"] for x in auto}
    if any(actions[uid] != "defer" for uid in auto_uids):
        raise ValueError("partial non-deferred action was auto-deferred")

    if not isinstance(result, dict) or result.get("status") != "complete" or type(result.get("completed_count")) is not int or result["completed_count"] != len(assigned_uids):
        raise ValueError("partial source result is not complete")
    if not isinstance(marker.get("worker_id"), str) or not marker["worker_id"].strip() or any(
        result.get(k) != marker.get(k) for k in ("plan_id", "batch_id", "claim_id", "worker_id")
    ):
        raise ValueError("partial source result owner/identity mismatch")
    decisions = result.get("decisions")
    if not isinstance(decisions, list) or not all(
        isinstance(x, dict) and isinstance(x.get("uid"), str) and x["uid"] for x in decisions
    ):
        raise ValueError("partial source result decisions invalid")
    by_uid = {decision["uid"]: decision for decision in decisions}
    if len(by_uid) != len(decisions) or set(by_uid) != assigned_uids:
        raise ValueError("partial source result UID set mismatch")
    for uid, action in actions.items():
        submitted = by_uid[uid].get("action")
        confidence = by_uid[uid].get("confidence")
        if action == "revise" and (submitted != "revise" or confidence not in ("high", "medium")):
            raise ValueError("partial revision not an eligible submitted revision")
        if action == "keep" and (submitted != "keep" or confidence != "high"):
            raise ValueError("partial keep not an eligible submitted keep")
        if action == "defer" and submitted != "defer" and uid not in auto_uids and not (submitted == "revise" and confidence == "low"):
            raise ValueError("partial defer lacks submitted or dynamic defer evidence")
    return admitted_set
