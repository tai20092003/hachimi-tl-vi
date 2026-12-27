"""Narrow, source-proven numerical unit equivalences for game localization."""
from __future__ import annotations

import re
from typing import Any


_TITLE = "从约15亿年前说你好"
_HISTORICAL_JRA_CLASSES = {
    "1000万下": "Hạng dưới 10 triệu yên",
    "1600万下": "Hạng dưới 16 triệu yên",
}


def is_verified_unit_scope(
    source: str, *, source_path: str | None = None, json_path: list[Any] | None = None,
) -> bool:
    return (
        source_path == "localize_dict.json" and source in _HISTORICAL_JRA_CLASSES
    ) or (
        source == _TITLE and source_path == "text_data_dict.json"
        and tuple(map(str, json_path or [])) == ("181", "501007703")
    )


def verified_unit_equivalence(
    source: str, target: str, *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> bool:
    """Accept only the declared semantic magnitude, not arbitrary digit loss.

    亿 = 100,000,000; the pinned 15亿 years are 1.5 billion years.
    万 = 10,000; the verified historical JRA class amounts are yen.
    """
    if source_path == "localize_dict.json" and source in _HISTORICAL_JRA_CLASSES:
        return target.strip().casefold() == _HISTORICAL_JRA_CLASSES[source].casefold()
    if source != _TITLE or source_path != "text_data_dict.json":
        return False
    if tuple(map(str, json_path or [])) != ("181", "501007703"):
        return False
    # Accept a Vietnamese decimal comma (or decimal point) for this one field.
    # Removing the verified expression must leave *no* additional digit tokens.
    matches = list(re.finditer(r"(?<![\d.,])1[,.]5\s+t[ỷỉ]\s+năm\b", target, re.IGNORECASE))
    if len(matches) != 1:
        return False
    match = matches[0]
    return not re.search(r"\d", target[:match.start()] + target[match.end():])
