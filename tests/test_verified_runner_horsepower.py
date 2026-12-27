from pathlib import Path

from hachimi_tl_vi.numeric_unit_identity import is_verified_unit_scope, verified_unit_equivalence
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
from scripts.harden_verified_runner_horsepower import (
    TOP_SOURCE, TOP_TARGET, RESTLESS_TARGET, SIS_TARGET,
    MILLION_TARGET, HUNDRED_THOUSAND_TARGET, harden,
)

ROOT = Path(__file__).resolve().parents[1]
SPARK = "能获得「十万马力」技能折扣的因子"
SPARK_TARGET = "Spark giúp giảm chi phí học Skill 「100.000 mã lực」"


def ctx(*path):
    return dict(source_path="text_data_dict.json", json_path=list(path))


def test_eleven_exact_runner_restless_and_horsepower_title_records():
    guard = TranslationQualityGuard(ROOT / "glossary")
    rows = [
        ("47", "201271", TOP_SOURCE, TOP_TARGET),
        ("47", "201281", "悍马娘", RESTLESS_TARGET),
        ("47", "103101111", "悍马娘姐姐", SIS_TARGET),
        ("47", "201411", "百万马力", MILLION_TARGET),
        ("47", "201412", "十万马力", HUNDRED_THOUSAND_TARGET),
    ]
    for i in range(1, 4):
        rows.extend([
            ("147", f"201410{i}", "十万马力", HUNDRED_THOUSAND_TARGET),
            ("172", f"201410{i}", SPARK, SPARK_TARGET),
        ])
    for category, key, source, target in rows:
        assert not guard.validate(source, target, **ctx(category, key)), key
        assert not semantic_guard_flags(source, target, **ctx(category, key)), key
    assert not harden(ROOT)


def test_runner_and_restless_rules_remain_strict_on_other_contexts():
    guard = TranslationQualityGuard(ROOT / "glossary")
    assert "locked_term_required:style.nige" in guard.validate(
        TOP_SOURCE, TOP_TARGET, **ctx("47", "999")
    )
    assert "community_required:common.style.front_runner" in guard.validate(
        "札幌领跑者", TOP_TARGET, **ctx("65", "999")
    )
    assert "community_required:common.style.front_runner" in guard.validate(
        "领跑", TOP_TARGET, **ctx("47", "999")
    )
    assert "locked_term_required:reviewed.skill_name.e03cd93256b6" in guard.validate(
        "悍马娘", "Uma Musume bất kham", **ctx("47", "201281")
    )
    assert not guard.validate(
        "心动☆悍马娘！", "Thót Tim☆Mã Nương Bất Kham!", **ctx("47", "100402111")
    )


def test_horsepower_number_word_equivalence_is_exact_and_fail_closed():
    guard = TranslationQualityGuard(ROOT / "glossary")
    for path, source, target, wrong in [
        (("47", "201411"), "百万马力", MILLION_TARGET, HUNDRED_THOUSAND_TARGET),
        (("47", "201412"), "十万马力", HUNDRED_THOUSAND_TARGET, MILLION_TARGET),
        (("147", "2014101"), "十万马力", HUNDRED_THOUSAND_TARGET, MILLION_TARGET),
        (("172", "2014101"), SPARK, SPARK_TARGET, "Spark giúp giảm chi phí học Skill 「1.000.000 mã lực」"),
    ]:
        assert is_verified_unit_scope(source, **ctx(*path))
        assert verified_unit_equivalence(source, target, **ctx(*path))
        assert not verified_unit_equivalence(source, wrong, **ctx(*path))
        assert "numeric_token_mismatch" in guard.validate(source, wrong, **ctx(*path))
        assert "numeric_token_mismatch" in semantic_guard_flags(source, wrong, **ctx(*path))
    for path, source, target in [
        (("47", "999"), "百万马力", MILLION_TARGET),
        (("65", "100561"), "百万马力", MILLION_TARGET),
        (("147", "999"), "十万马力", HUNDRED_THOUSAND_TARGET),
        (("172", "999"), SPARK, SPARK_TARGET),
    ]:
        assert not is_verified_unit_scope(source, **ctx(*path))
        assert "numeric_token_mismatch" in guard.validate(source, target, **ctx(*path))
        assert "numeric_token_mismatch" in semantic_guard_flags(source, target, **ctx(*path))
    for extra in [SPARK_TARGET + " 2", SPARK_TARGET + "「100.000 mã lực」"]:
        assert not verified_unit_equivalence(SPARK, extra, **ctx("172", "2014101"))
        assert "numeric_token_mismatch" in guard.validate(SPARK, extra, **ctx("172", "2014101"))
