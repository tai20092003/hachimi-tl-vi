"""Match aliases outside specific, independently verified compound spans."""
from __future__ import annotations

from typing import Any

from .item_alias_scope import verified_item_alias_spans


def mask_alias_occurrences(
    source: str, term: dict[str, Any], *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> str:
    """Mask only configured substrings; keep surrounding aliases matchable.

    This is an alias-search view, not a rewritten source record. A non-word
    separator avoids accidentally joining text on either side of a compound.
    """
    masks = term.get("exclude_alias_occurrences_within", [])
    if not isinstance(masks, list):
        masks = []
    item_masks = verified_item_alias_spans(
        source, str(term.get("id", "")), source_path=source_path, json_path=json_path,
    )
    for compound in sorted(
        (value for value in [*masks, *item_masks] if isinstance(value, str) and value),
        key=len, reverse=True,
    ):
        source = source.replace(compound, "\x00" * len(compound))
    return source
