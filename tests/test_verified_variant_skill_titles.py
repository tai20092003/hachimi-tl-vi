from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_verified_variant_skill_titles import SKILLS,prefixes
ROOT=Path(__file__).resolve().parents[1]

def test_all_104_exact_title_variant_keys_use_verified_same_skill_identity():
    guard=TranslationQualityGuard(ROOT/"glossary")
    n=0
    for fid,desc,fac,title,ja,target,skill,factor,keys,note in SKILLS:
        for p in prefixes(factor,keys):
            zh={"47":title,"147":fac,"172":desc}[p[0]]
            ctx=dict(source_path="text_data_dict.json",json_path=p)
            source=zh if p[0]!="172" else f"能获得「{zh}」技能折扣的因子"
            good=target if p[0]!="172" else f"Spark giúp giảm giá Skill 「{target}」"
            wrong="Tên khác" if p[0]!="172" else "Spark giúp giảm giá Skill 「Tên khác」"
            assert not guard.validate(source,good,**ctx),(skill,p)
            assert guard.validate(source,wrong,**ctx),(skill,p)
            n+=1
        outside=guard.validate(desc,"Tên khác",source_path="text_data_dict.json",json_path=["181","1"])
        assert not any(f"skill.verified_variant.{skill}" in flag for flag in outside)
    assert n==104
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    assert not {r["finding_id"] for r in active_findings(ledger)}.intersection(fid for fid,*_ in SKILLS)

def test_winning_ticket_wordplay_title_does_not_rename_the_character():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["47","100351"])
    assert not guard.validate("为你奉上、胜利奖券！","Tấm vé chiến thắng này, tặng bạn!",**ctx)
    ctx=dict(source_path="text_data_dict.json",json_path=["6","1035"])
    assert guard.validate("胜利奖券","Vé chiến thắng",**ctx)
    assert not guard.validate("胜利奖券","Winning Ticket",**ctx)

def test_determination_skill_title_remains_compatible_with_guts_stat_description():
    guard=TranslationQualityGuard(ROOT/"glossary")
    ctx=dict(source_path="text_data_dict.json",json_path=["172","10730101"])
    source="力量上限和根性上限提升 ,\\n能获得「熊熊燃烧的绝对意志」技能折扣的因子"
    target="Tăng giới hạn Power và Guts,\\nSpark giúp giảm giá Skill 「Quyết Tâm Tuyệt Đối Bùng Cháy」"
    assert not guard.validate(source,target,**ctx)
    assert guard.validate(source,target.replace("Guts","Ý chí"),**ctx)
