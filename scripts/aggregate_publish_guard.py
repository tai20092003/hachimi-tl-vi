"""Guard publication of a natively validated aggregate on a newer main.

Unrelated worker checkpoints can move main every few seconds. Never re-use
validation across changes to the inputs consumed by the aggregate. The caller
still has to perform a normal fast-forward push and verify remote ancestry.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess


_TASK = re.compile(
    r"work/parallel/(?P<epoch>[A-Za-z0-9_-]+)/"
    r"(?P<kind>claims|results|completed|aggregated)/"
    r"(?P<group>b[0-9]{4})/(?P<task>batch-[0-9]{5}-s[0-9]{2})\.json\Z"
)
_TASK_AREA = re.compile(r"work/parallel/[^/]+/(?:claims|results|completed|aggregated)/")
_REVIEW_EVIDENCE = re.compile(
    r"work/translation_review/(claims|results|completions)/"
    r"(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.json\Z"
)


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args],
                          check=True, capture_output=True).stdout


def _oid(root: Path, ref: str) -> str:
    return _git(root, "rev-parse", "--verify", ref + "^{commit}").decode("ascii").strip()


def _ancestor(root: Path, old: str, new: str) -> bool:
    proc = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", old, new],
                          capture_output=True)
    if proc.returncode not in (0, 1):
        raise ValueError("Cannot prove Git ancestry: " + proc.stderr.decode("utf-8", "replace"))
    return proc.returncode == 0


def _changed_paths(root: Path, old: str, new: str) -> set[str]:
    raw = _git(root, "diff", "--no-renames", "--name-only", "-z", old, new, "--")
    return {p.decode("utf-8", "strict") for p in raw.split(b"\0") if p}


def _identity(match: re.Match[str]) -> tuple[str, str]:
    return match["epoch"], match["task"]


def publication_blockers(root: Path, validated_base: str, validated_commit: str,
                         remote_main: str) -> list[str]:
    """Return precise blockers; an empty list permits ONLY a normal FF push.

    Every newly created aggregate marker and every task-local mutation
    (including deterministic invalid-result requeue) binds that task's
    *original* claim, completion and result contents. A change to any of those
    paths invalidates the earlier decision, even when it would not conflict
    during git rebase. All other repository paths are fail-closed by default.
    """
    base, candidate, remote = (_oid(root, ref) for ref in
                               (validated_base, validated_commit, remote_main))
    parents = _git(root, "show", "-s", "--format=%P", candidate).decode("ascii").split()
    if parents != [base]:
        return ["validated aggregate must be one ordinary child of the exact validated base"]
    if not _ancestor(root, base, remote):
        return ["remote main is not a verified descendant of validated base"]
    changed_by_candidate = _changed_paths(root, base, candidate)
    ambiguous = sorted(path for path in changed_by_candidate
                       if _TASK_AREA.match(path) and not _TASK.fullmatch(path))
    if ambiguous:
        return ["validated aggregate contains malformed task evidence path: " + path
                for path in ambiguous]
    selected = {_identity(m) for path in changed_by_candidate if (m := _TASK.fullmatch(path))}
    blockers: list[str] = []
    for path in sorted(_changed_paths(root, base, remote)):
        if path == "README.md" or _REVIEW_EVIDENCE.fullmatch(path):
            continue
        match = _TASK.fullmatch(path)
        if match and match["kind"] in {"claims", "results", "completed"}:
            if _identity(match) in selected:
                blockers.append("selected aggregate task evidence changed: " + path)
            else:
                # Newly completed or checkpointed unrelated tasks are not
                # part of this validated commit and must be retained.
                continue
        else:
            blockers.append("validation-sensitive path changed: " + path)
    return blockers


def integration_deferral(root: Path, now: datetime | None = None) -> str | None:
    """Retain pending results while an actual serial policy transition runs.

    Ordinary nonblocking maintenance research is NOT a reason to defer.
    Expired active records are not treated as live serial ownership.
    """
    now = now or datetime.now(timezone.utc)
    active_path = root / "work/translation_review/active_plan.json"
    if active_path.exists():
        active = json.loads(active_path.read_text(encoding="utf-8"))
        if active.get("status") == "refresh_pending":
            return "guarded policy refresh is pending"
    claim_path = root / "work/orchestration/maintenance_claim.json"
    if not claim_path.exists():
        return None
    claim = json.loads(claim_path.read_text(encoding="utf-8"))
    if claim.get("status") != "active" or claim.get("stage") not in {"finalizing", "ready_for_finalize"}:
        return None
    expiry = datetime.fromisoformat(str(claim["lease_expires_at"]).replace("Z", "+00:00"))
    if expiry.tzinfo is None:
        raise ValueError("serial maintenance lease has no timezone")
    if expiry > now:
        return "active serial integration lease"
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-serial", action="store_true")
    mode.add_argument("--validated-base")
    parser.add_argument("--validated-commit")
    parser.add_argument("--remote-main")
    args = parser.parse_args()
    if args.check_serial:
        reason = integration_deferral(args.repo_root)
        if reason:
            print("Aggregate deferred: " + reason)
            return 3
        print("Aggregate serial preflight OK")
        return 0
    if not args.validated_commit or not args.remote_main:
        parser.error("publication check requires validated commit and remote main")
    blockers = publication_blockers(args.repo_root, args.validated_base,
                                    args.validated_commit, args.remote_main)
    if blockers:
        for reason in blockers:
            print(reason)
        return 1
    print("Aggregate publication inputs unchanged; only ordinary fast-forward permitted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
