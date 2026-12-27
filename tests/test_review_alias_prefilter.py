"""Prefilter must never change actual term/context matching or fingerprints."""
import random

import pytest

from scripts.review_alias_prefilter import ReviewAliasPrefilter
from scripts.translation_review_common import (
    community_term_matches,
    item_scoped_context_hash,
    locked_term_matches,
)


def _locked(identifier, aliases, **kwargs):
    return {"id": identifier, "zh_cn": aliases, "target_vi": "Approved", "locked": True, **kwargs}


def _community(identifier, aliases, **kwargs):
    return {"id": identifier, "source_aliases": aliases, "preferred": "Approved", "accepted": ["Approved"], "forbidden": ["Rejected"], **kwargs}


def _compare(source, target, path, json_path, locked, community):
    lp = ReviewAliasPrefilter(locked, "zh_cn").candidates(source)
    cp = ReviewAliasPrefilter(community, "source_aliases").candidates(source)
    key = str(json_path[0]) if path == "localize_dict.json" else None
    assert locked_term_matches(source, target, locked, key=key, source_path=path, json_path=json_path) == locked_term_matches(source, target, lp, key=key, source_path=path, json_path=json_path)
    assert community_term_matches(key, source, target, community, source_path=path, json_path=json_path) == community_term_matches(key, source, target, cp, source_path=path, json_path=json_path)
    assert item_scoped_context_hash(key=key, source=source, source_path=path, json_path=json_path, locked_terms=locked, community_terms=community) == item_scoped_context_hash(key=key, source=source, source_path=path, json_path=json_path, locked_terms=lp, community_terms=cp)


@pytest.mark.parametrize("source", ["A", "BA", "GⅠ", "GI", " GⅠ ", "gⅠ", "A○", "A×", "café", "cafe\u0301", "长距离", "超长距离", "超长距离与长距离", "馬", "馬娘", "馬娘馬", "\u3000", "\0", "A\0B", "Long text without aliases"])
def test_unicode_exact_single_character_contains_mask_and_negative_cases(source):
    locked = [
        _locked("one", ["A"]),
        _locked("one_zh", ["馬"]),
        _locked("exact", [" GⅠ ", "\u3000"], match_mode="exact"),
        _locked("grade", ["GI", "A○", "A×"]),
        _locked("accent", ["café"]),
        _locked("accent_decomp", ["cafe\u0301"]),
        _locked("mask", ["长距离"], exclude_alias_occurrences_within=["超长距离"]),
        _locked("scoped", ["長距離", "长距离"], source_paths=["text_data_dict.json"], json_path_prefixes=[["140"]]),
        _locked("duplicate", ["馬娘", "馬娘"]),
        _locked("duplicate", ["馬娘"]),
        _locked("nul", ["\0", "A\0B"]),
        _locked("scalar", "馬娘"),
    ]
    community = [_community("exact", ["A", "GⅠ"], match_mode="exact"), _community("multi", ["馬娘", "A○"], exclude_source_exact=["馬娘"]), _community("mask", ["长距离"], exclude_alias_occurrences_within=["超长距离"])]
    for path, jp in [("text_data_dict.json", ["140", "1"]), ("text_data_dict.json", ["141", "1"]), ("localize_dict.json", ["Menu1"])]:
        _compare(source, "Approved Rejected", path, jp, locked, community)


def test_randomized_terms_and_duplicate_order_preserve_exact_context_hash():
    rng = random.Random(20261227)
    alphabet = "AAbGⅠ長距離馬娘○×é\u0301\u3000"
    def word():
        return "".join(rng.choice(alphabet) for _ in range(rng.randrange(1, 5)))
    locked = [_locked(str(i % 7), [word(), word()], match_mode=rng.choice(["exact", "contains"]), json_path_prefixes=[["140"]] if i % 5 == 0 else []) for i in range(90)]
    community = [_community(str(i % 3), [word(), word()], match_mode=rng.choice(["exact", "contains"])) for i in range(45)]
    for _ in range(120):
        source = rng.choice([word(), word()+word()+word(), " " + word() + " "])
        _compare(source, "Approved", "text_data_dict.json", [str(rng.choice([140, 141])), "1"], locked, community)


def test_dialogue_stat_scope_is_never_pruned_by_raw_alias_prefilter():
    locked = [
        _locked("voice-case", ["Wit"], match_mode="exact", character_dialogue_stat_scope="explicit_mechanic_only"),
        _locked("voice-one", ["智"], character_dialogue_stat_scope="explicit_mechanic_only"),
    ]
    community = [_community("voice-community", ["Wit"], match_mode="exact", character_dialogue_stat_scope="explicit_mechanic_only")]
    path = "character_system_text_dict.json"
    for source in ("witBuff", "WIT+3", "智Buff", "智+3", "ordinary wit", "普通话"):
        _compare(source, "Approved", path, ["1001", "1"], locked, community)
    assert locked_term_matches("witBuff", "Approved", locked, source_path=path, json_path=["1001", "1"])
    assert locked_term_matches("智Buff", "Approved", locked, source_path=path, json_path=["1001", "1"])
    assert community_term_matches(None, "witBuff", "Approved", community, source_path=path, json_path=["1001", "1"])
