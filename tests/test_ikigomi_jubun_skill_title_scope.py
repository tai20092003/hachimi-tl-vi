from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_ikigomi_jubun_skill_title_scope import PREFIXES,FINDING
ROOT=Path(__file__).resolve().parents[1]

def test_ikigomi_jubun_title_all_seven_pinned_skill_contexts():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for path in PREFIXES:
        ctx=dict(source_path="text_data_dict.json",json_path=path)
        s="干劲十足" if path[0]!="172" else "能获得「干劲十足」技能折扣的因子"
        good="Khí thế tràn đầy" if path[0]!="172" else "Spark giúp giảm giá Skill 「Khí thế tràn đầy」"
        bad="Tràn đầy nhiệt huyết" if path[0]!="172" else "Spark giúp giảm giá Skill 「Tràn đầy nhiệt huyết」"
        assert not guard.validate(s,good,**ctx)
        assert guard.validate(s,bad,**ctx)
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    assert FINDING not in {f["finding_id"] for f in active_findings(ledger)}

def test_skill_title_no_longer_overmatches_actual_enthusiastic_speech():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="character_system_text_dict.json",json_path=["1134","10010"])
    s="美浦宿舍的大扫除——杏目同学尤其\n干劲十足。她让我也产生了\n要努力的动力。"
    t="Đợt tổng vệ sinh ký túc xá Miho—— bạn Almond Eye\nđặc biệt hăng hái. Bạn ấy cũng truyền cho em\nđộng lực để cố gắng."
    assert not guard.validate(s,t,**ctx)
    assert not guard.validate("干劲十足的理由是……","Lý do hăng hái là…",source_path="text_data_dict.json",json_path=["181","400007322"])
    assert guard.validate("干劲提高1级","Tinh thần tăng 1 cấp",**ctx)
    assert not guard.validate("干劲提高1级","Mood tăng 1 cấp",**ctx)
