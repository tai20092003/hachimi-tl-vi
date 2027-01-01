from __future__ import annotations

from .bridge_credit import normalize_verified_bridge_credit
from .term_alias_mask import mask_alias_occurrences
from .dialogue_stat_scope import explicit_dialogue_stat_aliases
from .numeric_unit_identity import (
    existing_lucky_seven_spark_numeric_view,
    is_existing_lucky_seven_spark_scope,
    is_verified_unit_scope,
    numeric_token_counts,
    verified_unit_equivalence,
)
from .story_dialogue_scope import ORDINARY_WORD_NAME_IDS, is_dialogue, is_ordinary_speech, is_shared_speaker, names_speaker, numbers_reworded, without_footnote, without_race_title_words
from .ui_compact_scope import is_reviewed_compact_label
import json
from pathlib import Path
import re
from typing import Any


_IGNORABLE_NAME_SEPARATORS = {"\u200b", "\u200c", "\u200d", "\ufeff"}


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def _contains_any(text: str, values: list[str]) -> bool:
    normalized = _normalize(text)
    return any(_normalize(value) in normalized for value in values if value)


def _normalize_character_name(value: str) -> str:
    """Drop invisible generated separators without weakening visible name matching."""
    return "".join(ch for ch in str(value) if ch not in _IGNORABLE_NAME_SEPARATORS)


def _alias_matches(source: str, alias: str, mode: str = "contains") -> bool:
    if not alias:
        return False
    if mode == "exact":
        return source.strip() == alias.strip()
    if source == alias:
        return True
    return len(alias) >= 2 and alias in source


def _context_matches(
    term: dict[str, Any],
    *,
    key: str | None,
    source_path: str | None,
    json_path: list[Any] | None,
) -> bool:
    source_paths = _strings(term.get("source_paths"))
    if source_paths and (source_path is None or source_path not in source_paths):
        return False
    exact_keys = _strings(term.get("key_exact"))
    if exact_keys and (key is None or key not in exact_keys):
        return False
    prefixes = _strings(term.get("key_prefixes"))
    if prefixes and (key is None or not any(key.startswith(prefix) for prefix in prefixes)):
        return False
    raw_prefixes = term.get("json_path_prefixes", [])
    if raw_prefixes:
        if not isinstance(json_path, list):
            return False
        normalized = [str(value) for value in json_path]
        if not any(
            normalized[: len(raw if isinstance(raw, list) else [raw])]
            == [str(value) for value in (raw if isinstance(raw, list) else [raw])]
            for raw in raw_prefixes
        ):
            return False
    return True


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    return []


def _merge_bridge_config(manual: Any, generated: Any) -> dict[str, Any]:
    manual = manual if isinstance(manual, dict) else {}
    generated = generated if isinstance(generated, dict) else {}
    risks: list[dict[str, Any]] = []
    seen: set[tuple[str, ...]] = set()
    for payload in (manual, generated):
        for raw in payload.get("untrusted_sources", []):
            if not isinstance(raw, dict):
                continue
            aliases = tuple(sorted(v.strip() for v in _strings(raw.get("zh_cn_exact")) if v.strip()))
            if not aliases or aliases in seen:
                continue
            seen.add(aliases)
            risks.append(raw)
    return {
        "terms": [item for item in manual.get("terms", []) if isinstance(item, dict)],
        "untrusted_sources": risks,
    }


class TranslationQualityGuard:
    """Hard regression firewall for future translations.

    The prompt is still the first line of defense, but generated/manual translations
    are not trusted merely because they are fluent. This guard enforces only rules
    that are deterministic enough to block a merge:

    * reviewed player-facing/canonical terminology;
    * known zh-CN bridge calques and lossy exact source titles;
    * exact reviewed skill titles;
    * verified character-name mappings;
    * exact translations previously rejected by retrospective review;
    * numeric-token preservation.

    Heuristic voice/nuance checks stay in review instead of becoming hard failures.
    """

    def __init__(self, glossary_dir: str | Path = "glossary") -> None:
        root = Path(glossary_dir)
        self.term_registry = _load_json(root / "term_registry.json", {"terms": []})
        self.community = _load_json(root / "ui_community_terms.json", {"terms": []})
        self.skill_style = _load_json(root / "skill_name_style.json", {"canonical_examples": []})
        self.characters = _load_json(root / "characters.json", {"characters": {}})
        manual = _load_json(root / "source_bridge_terms.json", {"terms": [], "untrusted_sources": []})
        generated = _load_json(root / "source_bridge_risks.generated.json", {"untrusted_sources": []})
        self.bridge = _merge_bridge_config(manual, generated)
        self.regressions = _load_json(root / "translation_regressions.generated.json", {"entries": []})

    def _community_matches(
        self, source: str, key: str | None, source_path: str | None, json_path: list[Any] | None
    ) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for term in self.community.get("terms", []):
            if not isinstance(term, dict):
                continue
            exclusions = _strings(term.get("exclude_source_contains"))
            exact_exclusions = _strings(term.get("exclude_source_exact"))
            if (
                any(value in source for value in exclusions)
                or any(source.strip() == value.strip() for value in exact_exclusions)
            ):
                continue
            if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
                continue
            aliases = _strings(term.get("source_aliases"))
            mode = str(term.get("match_mode", "contains"))
            alias_source = mask_alias_occurrences(source, term, source_path=source_path, json_path=json_path)
            matched = explicit_dialogue_stat_aliases(source, aliases, term, source_path)
            if matched is None:
                matched = [alias for alias in aliases if _alias_matches(alias_source, alias, mode)]
            if matched and not (is_dialogue(source_path, json_path) and is_ordinary_speech(term, matched, source)):
                matches.append({"term": term, "aliases": matched})
        return matches

    def _without_quoted_skill_titles(self, source: str, target: str) -> str:
        """Hide a locked Skill title from forbidden-word checks only where it is quoted.

        A stat word banned as a label ("Thể lực" for Stamina) can be part of a
        reviewed title. Only the exact 「title」 whose source title is quoted in
        this source is hidden; every other occurrence is still checked.
        """
        for term in self.term_registry.get("terms", []):
            if not isinstance(term, dict) or not term.get("locked") or term.get("category") != "skill_name":
                continue
            title = str(term.get("target_vi", "")).strip()
            quoted = f"「{title}」"
            if title and quoted in target and any(f"「{alias}」" in source for alias in _strings(term.get("zh_cn"))):
                target = target.replace(quoted, "「」")
        return target

    def _regressions_for(self, source: str) -> list[dict[str, Any]]:
        """Regression memory by source text; rebuilt when the memory is replaced."""
        if getattr(self, "_regression_owner", None) is not self.regressions:
            index: dict[str, list[dict[str, Any]]] = {}
            for raw in self.regressions.get("entries", []):
                if isinstance(raw, dict):
                    index.setdefault(str(raw.get("source_text", "")), []).append(raw)
            self._regression_owner, self._regression_index = self.regressions, index
        return self._regression_index.get(source, [])

    def _exact_skill_target(self, source: str) -> str | None:
        stripped = source.strip()
        for item in self.skill_style.get("canonical_examples", []):
            if not isinstance(item, dict):
                continue
            if str(item.get("source_zh_cn", "")).strip() != stripped:
                continue
            target = str(item.get("target_vi", "")).strip()
            if target:
                return target
        return None

    def validate(
        self,
        source: str,
        target: str,
        *,
        uid: str | None = None,
        key: str | None = None,
        source_path: str | None = None,
        json_path: list[Any] | None = None,
    ) -> list[str]:
        errors: list[str] = []
        source = str(source)
        target = str(target)
        _, bridge_credit_errors = normalize_verified_bridge_credit(
            source, target, source_path=source_path, json_path=json_path,
        )
        errors.extend(bridge_credit_errors)

        dialogue = is_dialogue(source_path, json_path)
        if dialogue:
            source = without_footnote(source)
        source_numbers = numeric_token_counts(source)
        numeric_view = target
        # These three Spark records refer to a named skill, not a quantity of
        # seven. Account for the digit already preserved by its reviewed title;
        # numbers elsewhere in the target (including an extra "7") still count.
        if (
            is_existing_lucky_seven_spark_scope(source, source_path=source_path, json_path=json_path)
            and "「Lucky Seven」" in target
            and any(
                term.get("id") == "reviewed.skill_name.050f95956fcc"
                and term.get("locked")
                and term.get("target_vi") == "Lucky Seven"
                and "幸运7号" in _strings(term.get("zh_cn"))
                for term in self.term_registry.get("terms", [])
            )
        ):
            numeric_view = existing_lucky_seven_spark_numeric_view(
                source, target, source_path=source_path, json_path=json_path,
            )
        target_numbers = numeric_token_counts(numeric_view)
        unit_scope = is_verified_unit_scope(
            source, source_path=source_path, json_path=json_path,
        )
        numeric_matches = verified_unit_equivalence(
            source, target, source_path=source_path, json_path=json_path,
        ) if unit_scope else source_numbers == target_numbers
        short_names = dialogue or is_shared_speaker(source, source_path, json_path)
        if not numeric_matches and not (dialogue and numbers_reworded(source)):
            errors.append("numeric_token_mismatch")

        if dialogue:
            source = without_race_title_words(source, target)
        community_matches = self._community_matches(source, key, source_path, json_path)
        forbidden_view = self._without_quoted_skill_titles(source, target)
        community_aliases = {
            alias
            for match in community_matches
            for alias in match["aliases"]
        }
        for match in community_matches:
            term = match["term"]
            accepted = list(dict.fromkeys(_strings(term.get("accepted")) + _strings(term.get("compact"))))
            forbidden = _strings(term.get("forbidden"))
            term_id = str(term.get("id", "unknown"))
            if forbidden and _contains_any(forbidden_view, forbidden):
                errors.append(f"community_forbidden:{term_id}")
            if (
                bool(term.get("require_accepted", True)) and accepted and not _contains_any(target, accepted)
                and not is_reviewed_compact_label(
                    source, target, term_id, source_path=source_path, json_path=json_path,
                )
            ):
                errors.append(f"community_required:{term_id}")

        for term in self.term_registry.get("terms", []):
            if not isinstance(term, dict) or not bool(term.get("locked")):
                continue
            exclusions = _strings(term.get("exclude_source_contains"))
            exact_exclusions = _strings(term.get("exclude_source_exact"))
            if (
                any(value in source for value in exclusions)
                or any(source.strip() == value.strip() for value in exact_exclusions)
            ):
                continue
            if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
                continue
            expected = str(term.get("target_vi", "")).strip()
            if not expected:
                continue
            aliases = _strings(term.get("zh_cn"))
            mode = str(term.get("match_mode", "contains"))
            alias_source = mask_alias_occurrences(source, term, source_path=source_path, json_path=json_path)
            matched = explicit_dialogue_stat_aliases(source, aliases, term, source_path)
            if matched is None:
                matched = [alias for alias in aliases if _alias_matches(alias_source, alias, mode)]
            if not matched or (dialogue and is_ordinary_speech(term, matched, source)):
                continue
            # Documented precedence: player-facing community rules override an
            # older locked mapping for the same source alias.
            if any(alias in community_aliases for alias in matched):
                continue
            if short_names and str(term.get("category")) in {"character", "character_name"} and names_speaker(target, expected):
                continue
            if not _contains_any(target, [expected]) and not is_reviewed_compact_label(
                source, target, str(term.get("id", "unknown")), source_path=source_path, json_path=json_path,
            ):
                errors.append(f"locked_term_required:{term.get('id', 'unknown')}")

        bridge_term_matched = False
        for term in self.bridge.get("terms", []):
            if (
                any(value in source for value in _strings(term.get("exclude_source_contains")))
                or any(source.strip() == value.strip() for value in _strings(term.get("exclude_source_exact")))
            ):
                continue
            if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
                continue
            aliases = _strings(term.get("zh_cn"))
            mode = str(term.get("match_mode", "contains"))
            matched = explicit_dialogue_stat_aliases(source, aliases, term, source_path)
            if matched is None:
                matched = [alias for alias in aliases if _alias_matches(mask_alias_occurrences(source, term, source_path=source_path, json_path=json_path), alias, mode)]
            if not matched or (dialogue and is_ordinary_speech(term, matched, source)):
                continue
            bridge_term_matched = True
            term_id = str(term.get("id", "unknown"))
            accepted = _strings(term.get("accepted"))
            forbidden = _strings(term.get("forbidden"))
            if forbidden and _contains_any(target, forbidden):
                errors.append(f"source_bridge_forbidden:{term_id}")
            if bool(term.get("require_accepted", True)) and accepted and not _contains_any(target, accepted):
                errors.append(f"source_bridge_required:{term_id}")

        exact_skill = self._exact_skill_target(source)
        if exact_skill is not None and _normalize(target) != _normalize(exact_skill):
            errors.append("canonical_skill_title_mismatch")

        stripped_source = source.strip()
        for risk in self.bridge.get("untrusted_sources", []):
            if not isinstance(risk, dict):
                continue
            aliases = {v.strip() for v in _strings(risk.get("zh_cn_exact")) if v.strip()}
            if stripped_source not in aliases:
                continue
            # A later exact canonical skill rule or explicit bridge term resolves
            # the ambiguity. Otherwise automatic translation must stop instead of
            # guessing from the known-lossy zh-CN title.
            if exact_skill is None and not bridge_term_matched:
                errors.append(f"source_bridge_untrusted:{risk.get('id', 'unknown')}")

        character_map = self.characters.get("characters", {})
        if isinstance(character_map, dict):
            for char_id, raw in character_map.items():
                if not isinstance(raw, dict) or raw.get("identity_status") != "verified_game_id":
                    continue
                if dialogue and str(char_id) in ORDINARY_WORD_NAME_IDS:
                    continue
                canonical = _normalize_character_name(str(raw.get("canonical", "")).strip())
                if not canonical:
                    continue
                aliases = _strings(raw.get("zh_cn"))
                # Identity aliases may also have an independently verified
                # item-scoped non-name occurrence (e.g. a costume epithet).
                # Preserve the canonical character-map rule everywhere else.
                rule = dict(raw, id=f"character.identity.{char_id}")
                alias_source = mask_alias_occurrences(
                    source, rule, source_path=source_path, json_path=json_path,
                )
                if not any(_alias_matches(alias_source, alias) for alias in aliases):
                    continue
                if not _contains_any(target, [canonical]) and not (short_names and names_speaker(target, canonical)):
                    errors.append(f"character_name_required:{char_id}")

        for raw in self._regressions_for(source):
            regression_uid = str(raw.get("uid", ""))
            if regression_uid and uid and regression_uid != uid:
                # Source-level rejected forms are still useful across repeated UI
                # strings, but UID-specific memory gets exact identity matching.
                scope = str(raw.get("scope", "uid"))
                if scope != "source":
                    continue
            rejected = _strings(raw.get("rejected_targets"))
            if any(_normalize(target) == _normalize(value) for value in rejected if value):
                errors.append(f"known_bad_regression:{raw.get('id', regression_uid or 'unknown')}")

        return list(dict.fromkeys(errors))
