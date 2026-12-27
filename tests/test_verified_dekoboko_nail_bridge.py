from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import load_source_bridge_config,source_bridge_risk_matches
from scripts.merge_translation_review import _bridge_auto_defer_reasons
from scripts.harden_verified_dekoboko_nail_bridge import RISK,TARGET
ROOT=Path(__file__).resolve().parents[1]

def test_verified_nail_art_identity_replaces_only_one_lossy_bridge(unverified_bridge_fixture):
    g=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["47","201801"])
    assert not g.validate("凹凸马蹄",TARGET,**ctx)
    assert g.validate("凹凸马蹄","Móng ngựa lồi lõm",**ctx)
    assert not g.validate("凹凸马蹄","Móng ngựa lồi lõm",source_path="text_data_dict.json",json_path=["181","1"])
    cfg=load_source_bridge_config(ROOT)
    assert not source_bridge_risk_matches("凹凸马蹄",cfg["untrusted_sources"])
    assert not source_bridge_risk_matches("一念胜负",cfg["untrusted_sources"])
    assert source_bridge_risk_matches("待核实的技能名", [*cfg["untrusted_sources"], unverified_bridge_fixture])
    reasons,_,risks=_bridge_auto_defer_reasons(dict(source_text="凹凸马蹄",**ctx),TARGET,"revise","high",cfg["terms"],cfg["untrusted_sources"])
    assert not reasons and not risks
    resolved=json.loads((ROOT/"glossary/source_bridge_terms.json").read_bytes())["resolved_sources"]
    assert any(r["id"]==RISK and r["canonical_target"]==TARGET for r in resolved)
