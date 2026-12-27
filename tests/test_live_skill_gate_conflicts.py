import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_aoharu_ignition_finding import IGNITION_TITLES
from scripts.translation_review_common import (
    community_term_matches, load_community_terms, load_locked_terms, locked_term_matches,
)

ROOT = Path(__file__).resolve().parents[1]


def test_aoharu_all_five_exact_locks_agree_with_family():
    guard = TranslationQualityGuard(ROOT / "glossary")
    for source, legacy, target, index in IGNITION_TITLES.values():
        context = dict(source_path="text_data_dict.json", json_path=["147", f"2100{index}01"])
        assert not guard.validate(source, target, **context)
        assert guard.validate(source, legacy, **context)
        assert not guard.validate(source + "＋", target + "＋", **context)
    terms = load_community_terms(ROOT)
    assert not any(
        hit["id"] == "skill.aoharu_ignition.family"
        for hit in community_term_matches(None, "燃烧青春・速", "Bùng cháy thanh xuân・Tốc độ", terms,
            source_path="text_data_dict.json", json_path=["147", "2101101"])
    )


def test_super_long_masks_only_the_compound_span_in_both_matchers():
    guard = TranslationQualityGuard(ROOT / "glossary")
    context = dict(source_path="text_data_dict.json", json_path=["147", "2042902"])
    source, target = "超长距离恢复○", "Hồi phục cự ly siêu dài○"
    assert not guard.validate(source, target, **context)
    assert guard.validate(source, "Long", **context)
    assert not guard.validate("超长距离恢复◎", "Hồi phục cự ly siêu dài◎", **context)

    mixed = source + "，长距离比赛"
    assert guard.validate(mixed, target + ", cuộc đua", **context)
    assert not guard.validate(mixed, target + ", cuộc đua Long", **context)
    locks = load_locked_terms(ROOT)
    community = load_community_terms(ROOT)
    assert "distance.long" not in [row["id"] for row in locked_term_matches(source, target, locks, **context)]
    assert "distance.long" in [row["id"] for row in locked_term_matches(mixed, target, locks, **context)]
    assert "common.distance.long" not in [row["id"] for row in community_term_matches(None, source, target, community, **context)]
    assert "common.distance.long" in [row["id"] for row in community_term_matches(None, mixed, target, community, **context)]


def test_five_case_only_conflicts_do_not_forbid_their_preferred_title():
    ids = {
        "skill.jungle_pocket.twilight_blood_pact",
        "skill.katsuragi_ace.ketsui_ippitsu",
        "skill.katsuragi_ace.akatsuki_no_mihata",
        "skill.duramente.rasetsu_red_wing",
        "skill.rhein_kraft.zutto_zutto_kagayaite",
    }
    terms = load_community_terms(ROOT)
    guard = TranslationQualityGuard(ROOT / "glossary")
    actual = {}
    for term in terms:
        if term.get("id") not in ids:
            continue
        source, target = term["source_aliases"][0], term["preferred"]
        context = dict(source_path="text_data_dict.json", json_path=["147", "1"])
        accepted = community_term_matches(None, source, target, terms, **context)
        hit = next(row for row in accepted if row["id"] == term["id"])
        assert hit["accepted_present"] and not hit["forbidden_present"]
        assert f"community_forbidden:{term['id']}" not in guard.validate(source, target, **context)
        rejected = community_term_matches(None, source, "Tên sai", terms, **context)
        assert not next(row for row in rejected if row["id"] == term["id"])["accepted_present"]
        actual[term["id"]] = True
    assert set(actual) == ids
