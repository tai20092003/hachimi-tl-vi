"""Match aliases outside specific, independently verified compound spans."""
from __future__ import annotations

from typing import Any


def mask_alias_occurrences(source: str, term: dict[str, Any]) -> str:
    """Mask only configured substrings; keep surrounding aliases matchable.

    This is an alias-search view, not a rewritten source record. A non-word
    separator avoids accidentally joining text on either side of a compound.
    """
    masks = term.get("exclude_alias_occurrences_within", [])
    if not isinstance(masks, list):
        return source
    for compound in sorted(
        (value for value in masks if isinstance(value, str) and value),
        key=len, reverse=True,
    ):
        source = source.replace(compound, "\x00" * len(compound))
    return source
