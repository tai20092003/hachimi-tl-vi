from pathlib import Path
from hachimi_tl_vi.numeric_unit_identity import (
    _MISSION_THRESHOLDS,
    is_verified_unit_scope,
    verified_mission_threshold_value,
    verified_unit_equivalence,
)
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags

ROOT=Path(__file__).resolve().parents[1]
CTX=dict(source_path="text_data_dict.json",json_path=["190","1546"])

def test_all_fourteen_verified_mission_templates_and_amounts():
    native={10:"100 nghìn",20:"200 nghìn",50:"500 nghìn",100:"1 triệu",150:"1,5 triệu",200:"2 triệu",300:"3 triệu"}
    g=TranslationQualityGuard(ROOT/"glossary")
    assert len(_MISSION_THRESHOLDS)==14
    for template,amounts in _MISSION_THRESHOLDS.items():
        for amount in amounts:
            source=template.format(n=amount)
            correct=f"Tích lũy {native[amount]} trở lên"
            wrong=f"Tích lũy {amount} triệu trở lên"
            assert verified_mission_threshold_value(source,**CTX)==amount*10000
            assert is_verified_unit_scope(source,**CTX)
            assert verified_unit_equivalence(source,correct,**CTX)
            assert not verified_unit_equivalence(source,wrong,**CTX)
            assert "numeric_token_mismatch" not in g.validate(source,correct,**CTX)
            assert "numeric_token_mismatch" in g.validate(source,wrong,**CTX)
            assert "numeric_token_mismatch" not in semantic_guard_flags(source,correct,**CTX)
            assert "numeric_token_mismatch" in semantic_guard_flags(source,wrong,**CTX)

def test_mission_magnitude_parser_rejects_extra_signed_and_ambiguous_values():
    source="育成时粉丝数\\n累计获得200万人以上"
    for good in ("2 triệu","2.000.000","2,000,000","2 000 000","2000000","200 vạn","2000 nghìn","2000 ngàn"):
        assert verified_unit_equivalence(source,good,**CTX),good
    for bad in ("200 triệu","2.000 triệu","2.000.000 triệu","2 triệu triệu","-2 triệu","- 2 triệu","2,000.000","2 triệu 1","200","2 nghìn","2 triệu hoặc 200 vạn"):
        assert not verified_unit_equivalence(source,bad,**CTX),bad

def test_mission_normalization_never_applies_to_other_context_or_unverified_amount():
    source="育成时粉丝数\\n累计获得200万人以上"
    assert not is_verified_unit_scope(source,source_path="text_data_dict.json",json_path=["181","1546"])
    assert not is_verified_unit_scope(source,source_path="localize_dict.json",json_path=["190","1546"])
    assert not is_verified_unit_scope("200万人以上",**CTX)
    assert not is_verified_unit_scope(source.replace("200","75"),**CTX)
    source="在团队竞技场中累计获得\\n50万以上的得分"
    assert verified_unit_equivalence(source,"500 nghìn điểm",**CTX)
    assert not verified_unit_equivalence(source,"50 triệu điểm",**CTX)
