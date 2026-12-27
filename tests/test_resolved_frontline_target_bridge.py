from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import load_source_bridge_config,source_bridge_risk_matches,load_community_terms,community_term_matches
from scripts.merge_translation_review import _bridge_auto_defer_reasons
from scripts.harden_resolved_frontline_target_bridge import TITLE_KEYS,SPARK_KEYS,TARGET,RISK_ID
ROOT=Path(__file__).resolve().parents[1]

def test_verified_frontline_title_clears_only_resolved_bridge_risk(unverified_bridge_fixture):
    cfg=load_source_bridge_config(ROOT);risks=cfg["untrusted_sources"];terms=cfg["terms"]
    assert source_bridge_risk_matches("前行",risks)==[]
    assert not source_bridge_risk_matches("一念胜负",risks)  # Exact JP skill 203741 now verified.
    assert source_bridge_risk_matches("待核实的技能名", [*risks, unverified_bridge_fixture])
    manual=json.loads((ROOT/"glossary/source_bridge_terms.json").read_bytes())
    resolved=next(r for r in manual["resolved_sources"] if r["id"]==RISK_ID)
    assert resolved["canonical_target"]==TARGET
    for key in TITLE_KEYS:
        item=dict(source_text="前行",source_path="text_data_dict.json",json_path=key)
        reasons,_,matched_risks=_bridge_auto_defer_reasons(item,TARGET,"revise","high",terms,risks)
        assert reasons==[] and matched_risks==[]
        assert community_term_matches(None,"前行","Tiến lên",load_community_terms(ROOT),source_path=item["source_path"],json_path=key)

def test_all_seven_verified_title_and_spark_keys_require_same_target():
    g=TranslationQualityGuard(ROOT/"glossary")
    for key in TITLE_KEYS:
        ctx=dict(source_path="text_data_dict.json",json_path=key)
        assert not g.validate("前行",TARGET,**ctx)
        assert g.validate("前行","Tiến lên",**ctx)
    for key in SPARK_KEYS:
        ctx=dict(source_path="text_data_dict.json",json_path=key)
        assert not g.validate("能获得「前行」技能折扣的因子","Spark giúp giảm giá Skill 「Nhắm Tuyến Đầu」",**ctx)
        assert g.validate("能获得「前行」技能折扣的因子","Spark giúp giảm giá Skill 「Tiến lên」",**ctx)
    assert not any("frontline_target" in f for f in g.validate("稳步前行","Từng bước vững chắc",source_path="text_data_dict.json",json_path=["47","1"]))
