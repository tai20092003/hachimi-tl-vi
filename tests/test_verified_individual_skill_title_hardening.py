from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.canonical_findings import active_findings
from scripts.harden_verified_individual_skill_titles import SKILLS,prefixes

ROOT=Path(__file__).resolve().parents[1]

def test_verified_skill_titles_enforce_all_122_exact_source_keys():
    guard=TranslationQualityGuard(ROOT/"glossary")
    n=0
    for ids,zh,ja,target,skill,factor,keys,has_title,note in SKILLS:
        for path in prefixes(factor,keys,has_title):
            ctx=dict(source_path="text_data_dict.json",json_path=path)
            source=zh if path[0]!="172" else f"能获得「{zh}」技能折扣的因子"
            good=target if path[0]!="172" else f"Spark giúp giảm giá Skill 「{target}」"
            wrong="Tên khác" if path[0]!="172" else "Spark giúp giảm giá Skill 「Tên khác」"
            assert not guard.validate(source,good,**ctx),(skill,path)
            assert guard.validate(source,wrong,**ctx),(skill,path)
            n+=1
        outside=guard.validate(zh,"Tên khác",source_path="text_data_dict.json",json_path=["181","1"])
        assert not any(f"skill.verified_title.{skill}" in flag for flag in outside)
    assert n==122

def test_time_skill_actual_inheritance_grants_skill_hint_not_discount():
    guard=TranslationQualityGuard(ROOT/"glossary")
    s="耐力上限、力量上限与毅力上限提升，\\n可获得「千岁，以此流转」技能灵感的因子"
    ctx=dict(source_path="text_data_dict.json",json_path=["172","10630201"])
    t="Tăng giới hạn Stamina, Power và Guts,\\nSpark có thể nhận Skill Hint 「Ngàn Năm, Luân Chuyển」"
    assert not guard.validate(s,t,**ctx)
    assert guard.validate(s,t.replace("Skill Hint","giảm giá Skill"),**ctx)

def test_verified_skill_findings_closed_without_scope_leak():
    guard=TranslationQualityGuard(ROOT/"glossary")
    for s,p in [("暴走模式！",["47","202321"]),("[苍炎之誉]",["5","101103"])]:
        flags=guard.validate(s,"Tên khác",source_path="text_data_dict.json",json_path=p)
        assert not any("skill.verified_title." in flag for flag in flags)
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    active_ids={r["finding_id"] for r in active_findings(ledger)}
    assert not active_ids.intersection(fid for ids,*_ in SKILLS for fid in ids)
