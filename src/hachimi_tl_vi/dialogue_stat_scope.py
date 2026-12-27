"""Separate unambiguous gameplay stat mentions from ordinary character speech.

This filter is opt-in for reviewed generic stat/Mood rules and takes effect
only on character_system_text_dict.json. It never changes source text, skill
titles, UI labels or any other source domain.
"""
from __future__ import annotations

import re
from typing import Any

from .term_alias_mask import mask_alias_occurrences

DIALOGUE_STAT_FIELD = "character_dialogue_stat_scope"
EXPLICIT_MECHANIC_ONLY = "explicit_mechanic_only"
VOICE_PATH = "character_system_text_dict.json"
_NUMBER = r"(?:\d+(?:[.,]\d+)?|[零一二三四五六七八九十百千万亿两]+)"
_MODIFIER = r"(?:提升|提高|增加|下降|降低|减少|恢复|消耗|达到|超过|上升|增长|加|减)"
_ATTRIBUTE = r"(?:属性(?:值)?|数值|上限|加成|値|点数|等级|级别|ボーナス|レベル|Buff|Debuff)"
_STAT_PREFIX = r"(?:基础能力|基礎能力|能力値|属性|数值|ステータス)"


def uses_dialogue_stat_scope(term: dict[str, Any], source_path: str | None) -> bool:
    return source_path == VOICE_PATH and term.get(DIALOGUE_STAT_FIELD) == EXPLICIT_MECHANIC_ONLY


def explicit_dialogue_stat_aliases(
    source: str, aliases: list[str], term: dict[str, Any], source_path: str | None,
) -> list[str] | None:
    """None means ordinary matching, [] means no explicit stat usage in dialogue.

    Mechanical evidence must be attached to the alias itself. Training/status
    elsewhere in a sentence, or a number of laps/years, does not designate a stat.
    """
    if not uses_dialogue_stat_scope(term, source_path):
        return None
    masked = mask_alias_occurrences(source, term)
    result=[]
    for alias in aliases:
        if not alias:
            continue
        escaped = re.escape(alias)
        if masked.strip() == alias.strip():
            result.append(alias)
            continue
        patterns=(
            escaped + r"\s*" + _ATTRIBUTE,
            escaped + r"\s*[+＋\-－−]\s*" + _NUMBER,
            escaped + r"\s*" + _MODIFIER + r"\s*" + _NUMBER + r"(?:点|級|级|%)?",
            _MODIFIER + r"\s*" + _NUMBER + r"\s*(?:点|級|级)\s*(?:的)?\s*" + escaped,
            _STAT_PREFIX + r"\s*[\[【「『]?\s*" + escaped,
        )
        if any(re.search(expression, masked, re.IGNORECASE) for expression in patterns):
            result.append(alias)
    return result


def item_term_policy_view(term: dict[str, Any], source_path: str | None) -> dict[str, Any]:
    """Keep unrelated-source item hashes stable for a voice-only policy."""
    if source_path == VOICE_PATH or DIALOGUE_STAT_FIELD not in term:
        return term
    return {key:value for key,value in term.items() if key != DIALOGUE_STAT_FIELD}
