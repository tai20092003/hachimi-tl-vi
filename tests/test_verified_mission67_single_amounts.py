from pathlib import Path
from hachimi_tl_vi.numeric_unit_identity import verified_mission_threshold_value,verified_unit_equivalence,is_verified_unit_scope
from hachimi_tl_vi.verified_mission67_values import CATEGORY67_SINGLE_AMOUNT
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags
ROOT=Path(__file__).resolve().parents[1]

def test_pinned_mission67_exact_amounts_in_both_guard_entrypoints():
    cases=[
        ("1002600","活动期间累计获得50万粉丝数",500000,"500 nghìn","50 triệu"),
        ("1002601","活动期间累计获得100万粉丝数",1000000,"1 triệu","100 triệu"),
        ("1002602","活动期间累计获得200万粉丝数",2000000,"2 triệu","200 triệu"),
        ("1002609","在队伍竞技场累计获得100万以上分数",1000000,"1.000.000","100 triệu"),
        ("1002610","在队伍竞技场累计获得500万以上分数",5000000,"5 triệu","500 triệu"),
        ("1002611","在队伍竞技场累计获得1000万以上分数",10000000,"10 triệu","1000 triệu"),
        ("613904","杏目的粉丝数\\n累计达到1亿人",100000000,"100 triệu","1 tỷ"),
    ]
    g=TranslationQualityGuard(ROOT/"glossary")
    assert len(CATEGORY67_SINGLE_AMOUNT)==506
    for key,source,value,correct,wrong in cases:
        ctx=dict(source_path="text_data_dict.json",json_path=["67",key])
        assert verified_mission_threshold_value(source,**ctx)==value
        assert verified_unit_equivalence(source,correct,**ctx)
        assert not verified_unit_equivalence(source,wrong,**ctx)
        assert "numeric_token_mismatch" not in g.validate(source,correct,**ctx)
        assert "numeric_token_mismatch" in g.validate(source,wrong,**ctx)
        assert "numeric_token_mismatch" not in semantic_guard_flags(source,correct,**ctx)
        assert "numeric_token_mismatch" in semantic_guard_flags(source,wrong,**ctx)

def test_fingerprint_change_wrong_key_and_multiple_numbers_are_not_exempted():
    s="活动期间累计获得50万粉丝数"
    assert not is_verified_unit_scope(s.replace("50","51"),source_path="text_data_dict.json",json_path=["67","1002600"])
    assert not is_verified_unit_scope(s,source_path="text_data_dict.json",json_path=["67","1002601"])
    assert not is_verified_unit_scope(s,source_path="text_data_dict.json",json_path=["68","1002600"])
    assert not is_verified_unit_scope("①【第6天】获得2万以上粉丝完成育成",source_path="text_data_dict.json",json_path=["67","1000026"])
