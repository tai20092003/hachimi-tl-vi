from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard


def test_verified_lucky_seven_sparks_preserve_the_number_inside_the_name():
    guard = TranslationQualityGuard(Path(__file__).resolve().parents[1] / "glossary")
    source = "能获得「幸运7号」技能折扣的因子"
    target = "Spark giúp giảm chi phí học Skill 「Lucky Seven」"
    def errors(s, t, key="2015601", file="text_data_dict.json"):
        return guard.validate(s, t, source_path=file, json_path=["172", key])
    for key in ("2015601", "2015602", "2015603"):
        assert errors(source, target, key) == []
    assert "numeric_token_mismatch" in errors(source, target + " 7")
    assert "numeric_token_mismatch" in errors(source, target + " 15%")
    assert "numeric_token_mismatch" in errors(source, target.replace("Seven", "Saver"))
    assert "numeric_token_mismatch" in errors(source, target, key="2015611")
    assert "numeric_token_mismatch" in errors(source, target, file="story.json")
    assert "numeric_token_mismatch" in errors(source + " 20%", target)

