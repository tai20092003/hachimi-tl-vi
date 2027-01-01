"""Which glossary rules apply inside home and story dialogue.

UI labels name game systems, so "力量" on a label is the Power stat. In a
conversation the same word is ordinary speech ("strength"), "干劲" is somebody
being keen, and a four-character phrase that also happens to be a Skill title
is just a phrase. Names, Trainer and Mã Nương are still enforced everywhere.
"""
from __future__ import annotations

import re
from typing import Any

DIALOGUE_PREFIXES = ("assets/home/data/", "assets/story/data/")
# The client shows three rows of dialogue and the break is ours to choose.
MAX_DIALOGUE_ROWS = 3
_QUOTES = (("「", "」"), ("『", "』"), ("“", "”"), ('"', '"'))
_SYSTEM_CATEGORIES = {
    "skill_name", "skill", "stat", "state", "currency", "race_surface", "distance", "running_style",
    "support_unique_effect_name", "support_effect", "condition", "mechanic", "system_label",
}
_SYSTEM_ID_PREFIXES = (
    "common.stat.", "common.state.", "common.surface.", "common.distance", "common.style", "common.condition",
    "common.skill", "state.mood", "race.generic", "surface.", "character.no_reason",
)
# "1.4亿" is "140 triệu" and "1人" is "một mình"; the digits cannot match.
_REWORDED_NUMBER_RE = re.compile(r"\d\s*(?:万|亿|億)|(?<!\d)1人")
# 信念 (Believe) and 莫名其妙 (No Reason) are everyday words in conversation.
ORDINARY_WORD_NAME_IDS = {"1095", "1096"}
_NAME_WORD_RE = re.compile(r"[^\W\d_][\w'.]{2,}")


def is_dialogue(source_path: str | None, json_path: list[Any] | None) -> bool:
    return (
        isinstance(source_path, str) and source_path.startswith(DIALOGUE_PREFIXES)
        and isinstance(json_path, list) and bool(json_path) and json_path[-1] != "name"
    )


def is_shared_speaker(source: str, source_path: str | None, json_path: list[Any] | None) -> bool:
    """Name plate for two people talking at once; full names would not fit it."""
    return (
        isinstance(source_path, str) and source_path.startswith(DIALOGUE_PREFIXES)
        and isinstance(json_path, list) and json_path[-1:] == ["name"] and any(sign in source for sign in "&＆")
    )


def is_ordinary_speech(term: dict[str, Any], aliases: list[str], source: str) -> bool:
    """A system term that this dialogue line uses as a plain word."""
    term_id = str(term.get("id", ""))
    if term.get("category") not in _SYSTEM_CATEGORIES and not term_id.startswith(_SYSTEM_ID_PREFIXES):
        return False
    return not any(f"{left}{alias}{right}" in source for alias in aliases if len(alias) > 2 for left, right in _QUOTES)


def names_speaker(target: str, canonical: str) -> bool:
    """Friends use one part of a name: "Cap" alone is too short, "Oguri" is enough."""
    return any(word in target for word in _NAME_WORD_RE.findall(canonical) if len(word) >= 4 or word == canonical)


def numbers_reworded(source: str) -> bool:
    return bool(_REWORDED_NUMBER_RE.search(source))


def newline_count_allowed(source_path: str | None, json_path: list[Any] | None, source: str, target: str) -> bool:
    return is_dialogue(source_path, json_path) and target.count("\n") < max(MAX_DIALOGUE_ROWS, source.count("\n") + 1)
