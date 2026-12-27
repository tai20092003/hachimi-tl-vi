from pathlib import Path
import json
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_remaining_variant_titles import SKILLS
from scripts.harden_verified_variant_skill_titles import prefixes
from scripts.canonical_findings import active_findings
ROOT=Path(__file__).resolve().parents[1]
# Exact 172 pinned mechanics phrases; preserve literal source newline and
# stat cap/discount vs Skill Hint distinction, not synthetic bare title.
MECHANICS={
 '109201':('耐力上限与毅力上限提升，\\n可获得「{}」技能灵感的因子','Tăng giới hạn Stamina và Guts,\\nSpark giúp nhận Skill Hint 「{}」'),
 '108201':('速度上限和智力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Speed và Wit,\\nSpark giúp giảm giá Skill 「{}」'),
 '111501':('速度上限和耐力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Speed và Stamina,\\nSpark giúp giảm giá Skill 「{}」'),
 '109801':('力量上限和智力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Power và Wit,\\nSpark giúp giảm giá Skill 「{}」'),
 '107403':('速度上限、耐力上限与智力上限提升，\\n可获得「{}」技能灵感的因子。','Tăng giới hạn Speed, Stamina và Wit,\\nSpark giúp nhận Skill Hint 「{}」.'),
 '109902':('速度上限、耐力上限和智力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Speed, Stamina và Wit,\\nSpark giúp giảm giá Skill 「{}」'),
 '109701':('耐力上限力量上限和根性上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Stamina, Power và Guts,\\nSpark giúp giảm giá Skill 「{}」'),
 '108601':('速度上限和智力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Speed và Wit,\\nSpark giúp giảm giá Skill 「{}」'),
 '108602':('根性上限和力量上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Guts và Power,\\nSpark giúp giảm giá Skill 「{}」'),
 '108202':('速度上限与智力上限提升，\\n可获得「{}」技能灵感的因子','Tăng giới hạn Speed và Wit,\\nSpark giúp nhận Skill Hint 「{}」'),
 '103703':('耐力上限、根性上限和智力上限提升 ,\\n能获得「{}」技能折扣的因子','Tăng giới hạn Stamina, Guts và Wit,\\nSpark giúp giảm giá Skill 「{}」'),
}

def test_all_88_exact_title_and_factor_identities_preserve_mechanics():
    guard=TranslationQualityGuard(ROOT/'glossary');n=0
    for fids,desc,fac,title,ja,target,skill,factor,keys,note in SKILLS:
        for path in prefixes(factor,keys):
            ctx=dict(source_path='text_data_dict.json',json_path=path)
            alias={'47':title,'147':fac,'172':desc}[path[0]]
            source=alias if path[0]!='172' else MECHANICS[factor][0].format(alias)
            good=target if path[0]!='172' else MECHANICS[factor][1].format(target)
            bad='Tên khác' if path[0]!='172' else MECHANICS[factor][1].format('Tên khác')
            assert not guard.validate(source,good,**ctx),(skill,path,guard.validate(source,good,**ctx))
            assert guard.validate(source,bad,**ctx),(skill,path)
            n+=1
    assert n==88
    ledger=json.loads((ROOT/'glossary/canonical_findings.json').read_bytes());active={r['finding_id'] for r in active_findings(ledger)}
    assert not active.intersection(fid for fids,*_ in SKILLS for fid in fids)

def test_existing_approved_arrow_line_unchanged_and_owner_wedding_title_localized():
    guard=TranslationQualityGuard(ROOT/'glossary')
    for source,path,target in (('璀璨华丽的箭线',['47','110821'],'Arrow Line rực rỡ'),('熠熠华丽的箭线',['147','10820201'],'Arrow Line rực rỡ'),('至死不渝的爱',['47','110861'],'Mối Duyên Chẳng Thể Gỡ'),('至死不渝的爱',['147','10860201'],'Mối Duyên Chẳng Thể Gỡ')):
        ctx=dict(source_path='text_data_dict.json',json_path=path)
        assert not guard.validate(source,target,**ctx)
        assert guard.validate(source,'Tên khác',**ctx)


def test_scarlet_lily_bridge_resolution_preserves_historical_evidence_and_other_risks(unverified_bridge_fixture):
    from scripts.translation_review_common import load_source_bridge_config,source_bridge_risk_matches
    from scripts.merge_translation_review import _bridge_auto_defer_reasons
    resolved=json.loads((ROOT/'glossary/source_bridge_terms.json').read_bytes())['resolved_sources']
    row=next(r for r in resolved if r.get('id')=='curation.bridge.194d468aaef15a63')
    assert row['canonical_term_id']=='skill.verified_variant.100971' and row['evidence']
    risks=load_source_bridge_config(ROOT)['untrusted_sources']
    assert not source_bridge_risk_matches('情不自禁的绯色百合',risks)
    assert not source_bridge_risk_matches('一念胜负',risks)
    assert source_bridge_risk_matches('待核实的技能名', [*risks, unverified_bridge_fixture])
