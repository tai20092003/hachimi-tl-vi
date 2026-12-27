import pytest
from pathlib import Path

from hachimi_tl_vi.numeric_unit_identity import verified_unit_equivalence
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("source,target,wrong", [
    ("1000万下","Hạng dưới 10 triệu yên","Dưới 10 triệu"),
    ("1600万下","Hạng dưới 16 triệu yên","Dưới 16 triệu"),
])
def test_historical_class_exact_currency_and_label(source,target,wrong):
    guard=TranslationQualityGuard(ROOT/"glossary")
    context=dict(source_path="localize_dict.json",json_path=["Race0027"])
    assert not guard.validate(source,target,**context)
    assert "numeric_token_mismatch" not in semantic_guard_flags(source,target,**context)
    assert guard.validate(source,wrong,**context)
    assert guard.validate(source,target.replace("yên","USD"),**context)
    assert not verified_unit_equivalence(source,target,source_path="text_data_dict.json",json_path=["1","1"])
    assert not verified_unit_equivalence(source,target+" 2",**context)


def test_pinned_event_title_preserves_billion_year_magnitude():
    guard=TranslationQualityGuard(ROOT/"glossary")
    source="从约15亿年前说你好"
    target="Nói lời chào từ khoảng 1,5 tỷ năm trước"
    context=dict(source_path="text_data_dict.json",json_path=["181","501007703"])
    assert not guard.validate(source,target,**context)
    assert "numeric_token_mismatch" not in semantic_guard_flags(source,target,**context)
    for wrong in (target.replace("1,5","15"),target.replace("tỷ","triệu"),target+" 2",target.replace("năm","yên")):
        assert "numeric_token_mismatch" in guard.validate(source,wrong,**context)
    assert "numeric_token_mismatch" in guard.validate(source,target,source_path="text_data_dict.json",json_path=["181","501007704"])
    assert "numeric_token_mismatch" in guard.validate(source.replace("15","14"),target,**context)
