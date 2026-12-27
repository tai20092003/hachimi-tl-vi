"""Conservative source-alias candidate index for review-plan generation.

This is only a prefilter, not a terminology validator. Existing context,
exclusion/mask, alias and target matchers remain authoritative. The index lives
for a single registry snapshot and preserves original term order.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any


class ReviewAliasPrefilter:
    def __init__(self, terms: list[dict[str, Any]], alias_field: str) -> None:
        self._terms = list(terms)
        self._exact: dict[str, set[int]] = defaultdict(set)
        self._whole: dict[str, set[int]] = defaultdict(set)
        self._trie: dict[Any, Any] = {}
        self._end = object()
        self._fallback: set[int] = set()
        for index, term in enumerate(self._terms):
            raw = term.get(alias_field, [])
            # Keep any mask-aware or malformed/scalar alias rule for the original
            # matcher. The opt-in voice matcher also recognizes attached,
            # case-insensitive mechanic cues and one-character aliases. It
            # can match beyond the raw substring rules below; never prune it.
            if (
                not isinstance(raw, list)
                or term.get("exclude_alias_occurrences_within")
                or term.get("character_dialogue_stat_scope")
            ):
                self._fallback.add(index)
                continue
            aliases = [str(value) for value in raw if str(value)]
            for alias in aliases:
                if "\0" in alias:
                    self._fallback.add(index)
                    continue
                if str(term.get("match_mode", "contains")) == "exact":
                    # Exact matcher strips whitespace only: no case folding,
                    # Unicode normalization, token expansion or transliteration.
                    self._exact[alias.strip()].add(index)
                    continue
                # Nonexact matcher accepts an entire one-character alias but
                # will not accept it merely inside a longer source string.
                self._whole[alias].add(index)
                if len(alias) < 2:
                    continue
                node = self._trie
                for char in alias:
                    node = node.setdefault(char, {})
                node.setdefault(self._end, set()).add(index)

    def candidates(self, source: str) -> list[dict[str, Any]]:
        hits = set(self._fallback)
        hits.update(self._exact.get(source.strip(), ()))
        hits.update(self._whole.get(source, ()))
        # Raw Unicode codepoint substring lookup matches existing _alias_matches
        # semantics. Preserve original term order, including duplicate IDs.
        for start in range(len(source)):
            node = self._trie
            for offset in range(start, len(source)):
                node = node.get(source[offset])
                if node is None:
                    break
                hits.update(node.get(self._end, ()))
        return [self._terms[index] for index in sorted(hits)]
