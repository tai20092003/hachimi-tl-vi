from pathlib import Path

from hachimi_tl_vi.numeric_unit_identity import is_verified_unit_scope, verified_unit_equivalence, is_existing_lucky_seven_spark_scope
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
from scripts.harden_verified_lucky_seven_titles import harden

ROOT = Path(__file__).resolve().parents[1]
ROWS = [("47", "201561", "豪运7号", "Super Lucky Seven"),
        ("47", "201562", "幸运7号", "Lucky Seven")]
ROWS += [("147", f"201560{i}", "幸运7号", "Lucky Seven") for i in range(1, 4)]
SPARK = "能获得「幸运7号」技能折扣的因子"
SPARK_TARGET = "Spark giúp giảm chi phí học Skill 「Lucky Seven」"


def ctx(category, key):
    return dict(source_path="text_data_dict.json", json_path=[category, key])


def test_five_exact_written_seven_skill_titles_and_existing_three_sparks():
    guard = TranslationQualityGuard(ROOT / "glossary")
    rows = ROWS + [("172", f"201560{i}", SPARK, SPARK_TARGET) for i in range(1, 4)]
    for category, key, source, target in rows:
        context = ctx(category, key)
        if category == "172":
            assert is_existing_lucky_seven_spark_scope(source, **context), key
        else:
            assert is_verified_unit_scope(source, **context), key
            assert verified_unit_equivalence(source, target, **context), key
        assert structural_qa(source, target, **context)["passed"], key
        assert not guard.validate(source, target, **context), key
        assert not semantic_guard_flags(source, target, **context), key
    assert not harden(ROOT)


def test_written_seven_equivalence_rejects_wrong_context_and_numeric_value():
    guard = TranslationQualityGuard(ROOT / "glossary")
    for category, key, source, target in ROWS:
        context = ctx(category, key)
        wrong_title = "Lucky Seven" if target == "Super Lucky Seven" else "Super Lucky Seven"
        for bad in [wrong_title, "Lucky Six", target + " 7", target + " 2%"]:
            assert not verified_unit_equivalence(source, bad, **context)
            assert "numeric_token_mismatch" in guard.validate(source, bad, **context)
            assert "numeric_token_mismatch" in semantic_guard_flags(source, bad, **context)
        other = ctx(category, "999")
        assert not is_verified_unit_scope(source, **other)
        assert "numeric_token_mismatch" in guard.validate(source, target, **other)
        assert "numeric_token_mismatch" in semantic_guard_flags(source, target, **other)
        assert not is_verified_unit_scope(source + "!", **context)
    context = ctx("47", "201562")
    assert not is_verified_unit_scope("第7次", **context)
    assert "numeric_token_mismatch" in guard.validate("第7次", "Lần thứ bảy", **context)
    assert "numeric_token_mismatch" in semantic_guard_flags("第7次", "Lần thứ bảy", **context)
