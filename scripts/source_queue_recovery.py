"""Resolve a single explicitly verified source-queue recovery, never moving refs."""
from __future__ import annotations

import json
from pathlib import Path


def resolve_restored_queue_ref(repo_root: Path, ref: str, source_commit: str) -> str:
    path = repo_root / "work/source_queue_recovery.json"
    if not path.exists():
        return ref
    recovery = json.loads(path.read_text(encoding="utf-8"))
    if (
        recovery.get("schema_version") == 1
        and recovery.get("source_commit") == source_commit
        and recovery.get("lost_source_queue_commit") == ref
    ):
        restored = recovery["restored_source_queue_commit"]
        if not isinstance(restored, str) or len(restored) != 40 or any(c not in "0123456789abcdef" for c in restored):
            raise ValueError("invalid recovered source queue commit")
        return restored
    return ref


def accepted_recovered_queue_refs(repo_root: Path, current_ref: str, source_commit: str) -> tuple[str, ...]:
    path = repo_root / "work/source_queue_recovery.json"
    if not path.exists():
        return ()
    recovery = json.loads(path.read_text(encoding="utf-8"))
    old = recovery.get("lost_source_queue_commit")
    if isinstance(old, str) and old != current_ref and resolve_restored_queue_ref(repo_root, old, source_commit) == current_ref:
        return (old,)
    return ()
