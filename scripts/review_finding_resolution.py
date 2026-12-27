"""Recompute review gates with the same scoped evidence resolvers as Sync Context."""
from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any

_PREFIX = f"{__package__}." if __package__ else ""
_base = import_module(_PREFIX + "canonical_findings").refresh_canonical_resolutions
_scoped = import_module(_PREFIX + "resolve_scoped_canonical_overrides").resolve_scoped_canonical_overrides
_POST_RESOLVERS = tuple(
    import_module(_PREFIX + "resolve_" + name).resolve
    for name in (
        "context_guard_findings",
        "heart_flutter_support_title_finding",
        "running_style_narrative_finding",
        "regenerated_super_long_distance_context_finding",
        "regenerated_aoharu_ignition_finding",
        "regenerated_initial_friendship_finding",
        "regenerated_grand_live_performance_stats_findings",
    )
)


def refresh_review_resolutions(repo_root: Path, ledger: dict[str, Any]) -> dict[str, Any]:
    """Do not trust stale resolutions. Recheck all evidence, without writing to the repo."""
    current = _scoped(repo_root, _base(repo_root, ledger))
    if current.get("findings"):
        for resolve in _POST_RESOLVERS:
            resolve(repo_root, ledger=current)
    return current
