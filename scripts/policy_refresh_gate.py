"""Route a guarded canonical policy refresh to the retrospective merger.

A pending refresh must remain closed until eligible prior completions have
been validated/merged and the review plan rebuilt from that exact resulting
current text and reviewed index. The ordinary plan sync must not reopen first.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

FALLBACK_CONCLUSIONS = {"failure", "cancelled", "timed_out", "startup_failure"}


def refresh_mode(root: Path, event: str, merger_conclusion: str = "") -> str:
    active = json.loads((root / "work/translation_review/active_plan.json").read_text(encoding="utf-8"))
    state = json.loads((root / "work/parallel_state.json").read_text(encoding="utf-8"))
    gate = state.get("translation_review_gate", {})
    pending = active.get("status") == "refresh_pending"
    if pending:
        if not (
            gate.get("enabled") is True
            and gate.get("claims_allowed") is False
            and gate.get("concurrent_translation_enabled") is False
            and type(gate.get("review_worker_cap")) is int
            and gate["review_worker_cap"] == 0
            and active.get("plan_id") == gate.get("active_plan_id")
            and active.get("plan_id")
        ):
            raise ValueError("Inconsistent refresh_pending plan/closed translation gate")
        if event == "merge":
            return "pending_merge"
        if event == "workflow_run":
            return "fallback_merge" if merger_conclusion in FALLBACK_CONCLUSIONS else "noop"
        return "defer_to_merger"
    if event == "workflow_run":
        return "noop"
    return "normal"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--event", required=True, choices=("push", "workflow_dispatch", "schedule", "workflow_run", "merge"))
    parser.add_argument("--merger-conclusion", default="")
    args = parser.parse_args()
    print(refresh_mode(args.repo_root, args.event, args.merger_conclusion))


if __name__ == "__main__":
    main()
