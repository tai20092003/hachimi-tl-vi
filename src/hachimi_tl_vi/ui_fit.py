"""Measure interface text against the room its control has, in real font widths.

Widths are em units of the font the client ships (see glossary/ui_font_widths.json).
A line's room is the widest of: the rule in UI_TRANSLATION_RULES.md applied to the
original line, the width another shipped language pack already uses at that key, and
(for text_data) the usual width of its category. Only numbers are stored.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import unicodedata
from typing import Any, Iterator

from .story_dialogue_scope import DIALOGUE_PREFIXES, MAX_DIALOGUE_ROWS, is_dialogue

_TAG_RE = re.compile(r"<[^<>\r\n]+>")
_PLACEHOLDER_RE = re.compile(
    r"\{[^{}\r\n]+\}|%(?:\d+\$)?[-+0 #]*\d*(?:\.\d+)?[sdif]|\$\([^\)\r\n]+\)|\$[A-Za-z_]\w*"
)
_NEWLINE_RE = re.compile(r"\\n|\r\n|\n|\r")
INTERFACE_FILES = ("localize_dict.json", "hashed_dict.json", "text_data_dict.json")
CAPTION_FILES = ("character_system_text_dict.json", "race_jikkyo_comment_dict.json", "race_jikkyo_message_dict.json")
# Home and story dialogue boxes: 21 em at the client's 42 px text, three rows.
DIALOGUE_BOX_EM = 21
DIALOGUE_BOX_COLUMNS = 40
# A runner's name or value fills these in at run time.
_COMMENTARY_VARIABLE_RE = re.compile(r"%[a-z]+(?:_[a-z0-9]+)*|\$\([^)]*\)")
_COMMENTARY_VARIABLE_COLUMNS = "x" * 16


def line_budget(source_width: float) -> float:
    """The width rule of UI_TRANSLATION_RULES.md."""
    return max(5.0, source_width * 1.55 + 0.5)


class UiFit:
    def __init__(self, glossary_dir: str | Path = "glossary") -> None:
        root = Path(glossary_dir)
        font = json.loads((root / "ui_font_widths.json").read_text(encoding="utf-8"))
        self.widths: dict[str, float] = {
            char: units / font["units_per_em"]
            for units, chars in ((int(k), v) for k, v in font["advance"].items())
            for char in chars
        }
        self.limits = json.loads((root / "ui_fit_limits.json").read_text(encoding="utf-8"))
        self.space = self._char(" ")

    def _char(self, char: str) -> float:
        if unicodedata.combining(char):
            return 0.0
        known = self.widths.get(char)
        if known is not None:
            return known
        return 1.0 if unicodedata.east_asian_width(char) in "WFA" else 0.6

    def _text(self, text: str) -> float:
        return sum(map(self._char, text))

    @staticmethod
    def _lines(text: str) -> list[str]:
        return _NEWLINE_RE.split(_PLACEHOLDER_RE.sub("00", _TAG_RE.sub("", text)))

    def width(self, text: str) -> float:
        """Width of the widest prescribed line, tags hidden, placeholders as two digits."""
        return max(self._text(line.strip(" ")) for line in self._lines(text))

    def wrapped_lines(self, text: str, em: float) -> int:
        """How many lines the text takes when the client wraps it at ``em``."""
        count = 0
        for line in self._lines(text):
            used, rows = 0.0, 1
            for word in line.split(" "):
                size = self._text(word)
                if used and used + self.space + size > em:
                    rows, used = rows + 1, size
                else:
                    used += size + (self.space if used else 0.0)
            count += rows
        return count

    def limit(self, source_path: str, json_path: list[Any]) -> float | None:
        """Stored room for a known key; None when the key has not been measured."""
        table = self.limits["files"].get(source_path)
        if table is None:
            return None
        keys = list(map(str, json_path))
        if source_path != "text_data_dict.json":
            return table.get(keys[0]) if len(keys) == 1 else None
        category = table.get(keys[0]) if len(keys) == 2 else None
        if category is None:
            return None
        return category["wider"].get(keys[1], category["usual"])

    @staticmethod
    def column_rows(text: str, columns: int) -> int:
        """Rows after the client's own wrapper, which counts columns instead of em."""
        rows = 0
        for line in _NEWLINE_RE.split(_COMMENTARY_VARIABLE_RE.sub(_COMMENTARY_VARIABLE_COLUMNS, _TAG_RE.sub("", text))):
            used, count = 0, 1
            for word in line.split(" "):
                size = sum(
                    0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in word
                )
                if used and used + 1 + size > columns:
                    count, used = count + 1, size
                else:
                    used += size + (1 if used else 0)
            rows += count
        return rows

    def _check_dialogue(self, text: str) -> str | None:
        """Home files switch the client's wrapper off, so every break must be in the text."""
        lines = text.split("\n")
        if len(lines) > MAX_DIALOGUE_ROWS:
            return f"{len(lines)} rows, room for {MAX_DIALOGUE_ROWS}"
        for number, line in enumerate(lines, 1):
            if self.column_rows(line, DIALOGUE_BOX_COLUMNS) > 1 or self.wrapped_lines(line, DIALOGUE_BOX_EM) > 1:
                return f"row {number} is wider than {DIALOGUE_BOX_EM} em or {DIALOGUE_BOX_COLUMNS} columns"
        return None

    def _check_caption(self, source_path: str, keys: list[str], text: str) -> str | None:
        box = self.limits["captions"][source_path]
        if "columns" in box:
            rows, allowed, unit = self.column_rows(text, box["columns"]), box["rows"], f"{box['columns']} columns"
        else:
            voice = keys[-1]
            em, allowed = box["wider"].get("/".join(keys)) or box["boxes"].get(f"{len(voice)}:{voice[:2]}", box["default"])
            rows, unit = self.wrapped_lines(text, em), f"{em} em"
        return None if rows <= allowed else f"{rows} rows at {unit}, room for {allowed}"

    def check(
        self, source_path: str, json_path: list[Any], text: str, *, source_text: str | None = None,
    ) -> str | None:
        """Return why ``text`` does not fit, or None. ``source_text`` covers new keys."""
        keys = list(map(str, json_path))
        if source_path in CAPTION_FILES:
            return self._check_caption(source_path, keys, text)
        if is_dialogue(source_path, keys):
            return self._check_dialogue(text)
        if source_path not in INTERFACE_FILES:
            return None
        reviewed = self.limits["reviewed_wide"].get(source_path, {}).get("/".join(keys))
        category = keys[0] if source_path == "text_data_dict.json" else None
        wrap = self.limits["wrapped_categories"].get(category or "")
        if wrap is not None:
            rows = self.wrapped_lines(text, wrap["em"])
            allowed = max(wrap["lines"], reviewed or 0)
            return None if rows <= allowed else f"{rows} lines at {wrap['em']} em, room for {allowed}"
        room = self.limit(source_path, json_path)
        if room is None:
            if source_text is None:
                return None
            room = line_budget(self.width(source_text))
        allowed = max(room * self.limits["tolerance"].get(source_path, 1.0), reviewed or 0)
        measured = self.width(text)
        return None if measured <= allowed + 0.011 else f"{measured:.2f} em, room for {allowed:.2f}"

    @staticmethod
    def dialogue_files(localized_root: Path) -> list[str]:
        """Home and story files present in a checkout, relative to localized_data."""
        return sorted(
            path.relative_to(localized_root).as_posix()
            for prefix in DIALOGUE_PREFIXES for path in (localized_root / prefix).rglob("*.json")
        )

    def check_document(self, source_path: str, document: Any) -> Iterator[tuple[list[str], str, str]]:
        for path, text in _leaves(document):
            problem = self.check(source_path, path, text)
            if problem:
                yield path, text, problem


def _leaves(node: Any, path: tuple[str, ...] = ()) -> Iterator[tuple[list[str], str]]:
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _leaves(value, (*path, str(key)))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _leaves(value, (*path, str(index)))
    elif isinstance(node, str):
        yield list(path), node
