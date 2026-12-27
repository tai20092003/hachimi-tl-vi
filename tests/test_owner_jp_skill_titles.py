from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.owner_jp_skill_titles import TITLES
from scripts.harden_verified_owner_jp_skill_titles import harden
from scripts.replay_verified_hardeners import checked_order
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/owner_jp_skill_titles.json").read_bytes())
ITEMS=FIXTURE["rows"]


def ctx(r):return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_owner_jp_all_103_exact_source_records_and_priority_ticket_title():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(TITLES)==13 and len(ITEMS)==len({r["uid"] for r in ITEMS})==103
    assert Counter(r["decision_id"] for r in ITEMS)=={row.decision:len(row.keys) for row in TITLES}
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ITEMS:
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert not q.validate(s,t,**c),(r["json_path"],q.validate(s,t,**c))
        assert not semantic_guard_flags(s,t,**c),r["json_path"]
        assert structural_qa(s,t,**c)["passed"],r["json_path"]
        old=t.replace(r["title"],r["prior_jp"])
        assert "community_forbidden:"+r["rule_id"] in q.validate(s,old,**c)
        assert "community_required:"+r["rule_id"] in q.validate(s,old,**c)
        wrong=t.replace(r["title"],"Tên Kỹ Năng Khác")
        assert "community_required:"+r["rule_id"] in q.validate(s,wrong,**c)
    ticket=next(r for r in ITEMS if r['json_path']==['47','110351'])
    assert ticket['title']=='Vươn Tới Bên Kia Giấc Mơ!'
    assert checked_order(ROOT)[0]=='harden_verified_owner_jp_skill_titles'
    assert not harden(ROOT)


def test_exact_lock_scope_and_preservation_of_non_jp_official_title_identities():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ITEMS:
        wrong=r['proposed_text'].replace(r['title'],r['prior_jp'])
        for outside in (dict(source_path='text_data_dict.json',json_path=[r['json_path'][0],'999999999']),dict(source_path='other.json',json_path=r['json_path'])):
            errors=q.validate(r['source_text'],wrong,**outside)
            assert 'community_required:'+r['rule_id'] not in errors
            assert 'community_forbidden:'+r['rule_id'] not in errors
    for source,key,target in (
        ('跃动舞步♪锁定！','120241','HOP STEP♪LOCK ON!'),
        ('闪亮跑道','100821','Shining Runway'),
        ('情报：已捕获','100801','Info: Acquired'),
        ('翩翩起舞惜当下','110711','Danser le présent'),
        ('可喜可贺大欢声！','101311','¡Qué alegría!'),
    ):
        c=dict(source_path='text_data_dict.json',json_path=['47',key])
        assert not q.validate(source,target,**c),(key,q.validate(source,target,**c))
        assert any(x.startswith(('locked_term_required:','community_required:')) for x in q.validate(source,'Tên Khác',**c)),key
    # 210351 is a different gold Skill; the verified 210352 title does not
    # leak to it even when the source alias is deliberately presented there.
    wrong=q.validate('世代改变者','Tên Khác',source_path='text_data_dict.json',json_path=['47','210351'])
    assert 'community_required:skill.jidai_wo_kaeru_mono.preserve_japanese_title' not in wrong


def test_exact_migration_keeps_ids_source_evidence_and_optimized_matcher_parity():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT);lp,cp=ReviewAliasPrefilter(l,'zh_cn'),ReviewAliasPrefilter(c,'source_aliases')
    registry={r['id']:r for r in l};community={r['id']:r for r in c}
    reviews={r['decision_id']:r for r in json.loads((ROOT/'glossary/terminology_reviews.json').read_bytes())['decisions']}
    findings={r['finding_id']:r for r in json.loads((ROOT/'glossary/canonical_findings.json').read_bytes())['findings']}
    for row in TITLES:
        a,b,d=registry[row.registry],community[row.community],reviews[row.decision]
        assert a['target_vi']==b['preferred']==d['target_vi']==row.vi
        assert a['ja']==d['ja']==[row.jp] and a['zh_cn']==row.sources
        assert a['review']['decision_id']==row.decision
        for field,val in row.scope.items():assert a[field]==b[field]==d[field]==val
        for fid in row.findings:
            f=findings[fid]
            assert f['canonical_resolution']['target_vi']==row.vi
            assert f['review_resolution']['decision_id']==row.decision and f['review_resolution']['target_vi']==row.vi
            assert f['evidence'] and all(e['json_path'] in row.keys for e in f['evidence'])
    for r in ITEMS:
        s,t,x=r['source_text'],r['proposed_text'],ctx(r);lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
