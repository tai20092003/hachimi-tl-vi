from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_linked_skill_titles import harden, ROWS, HOP
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_linked_skill_titles.json").read_bytes())
ITEMS=FIXTURE["rows"]


def ctx(r):
    return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_twenty_three_exact_original_inherited_and_factor_spark_pairs():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ITEMS)==len({r["uid"] for r in ITEMS})==184
    assert Counter(r["original_id"] for r in ITEMS)=={r[0]:8 for r in (*ROWS,HOP)}
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ITEMS:
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert structural_qa(s,t,**c)["passed"],r["json_path"]
        assert not q.validate(s,t,**c),(r["json_path"],q.validate(s,t,**c))
        assert not semantic_guard_flags(s,t,**c),r["json_path"]
        wrong=t.replace(r["title"],"Kỹ Năng Khác")
        assert any(f.startswith(("locked_term_required:","community_required:")) for f in q.validate(s,wrong,**c)),r["json_path"]
    assert not harden(ROOT)
    order=checked_order(ROOT)
    assert order.index("harden_verified_promo_brand_spark_scope")<order.index("harden_verified_linked_skill_titles")
    assert "harden_verified_linked_skill_titles" in COMPILE_AFTER


def test_linked_title_rules_are_item_scoped_and_prior_hop_rule_preserved():
    q=TranslationQualityGuard(ROOT/"glossary");community=load_community_terms(ROOT)
    prior=next(r for r in json.loads((ROOT/"glossary/ui_community_terms.json").read_bytes())["terms"] if r["id"]=="skill.hop_step_lock_on")
    assert prior["preferred"]==HOP[5] and prior["json_path_prefixes"]==[["147"]] and prior["match_mode"]=="exact"
    for r in ITEMS:
        if r["original_id"]==HOP[0] and r["json_path"][0]=="147":
            continue
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        rule_id="skill.hop_step_lock_on.linked" if r["original_id"]==HOP[0] else "skill.verified_linked."+r["original_id"]
        wrong=t.replace(r["title"],"Kỹ Năng Khác")
        assert "community_required:"+rule_id in q.validate(s,wrong,**x)
        one=[rr for rr in community if rr["id"]==rule_id]
        assert len(one)==1
        assert community_term_matches(None,s,wrong,one,**x)
        for outside in (
            dict(source_path=r["source_path"],json_path=[r["json_path"][0],"999999999"]),
            dict(source_path="other.json",json_path=r["json_path"]),
        ):
            assert "community_required:"+rule_id not in q.validate(s,wrong,**outside)
            assert not community_term_matches(None,s,wrong,one,**outside)
    exact_latin={"110101":"Joyful Voyage!","110711":"Danser le présent","100801":"Info: Acquired","120241":"HOP STEP♪LOCK ON!"}
    assert all(r["title"]==exact_latin[r["original_id"]] for r in ITEMS if r["original_id"] in exact_latin)
    power=next(r for r in ITEMS if r["json_path"]==["172","10390201"])
    assert "Power" in power["proposed_text"] and "Uy Lực Hứng Khởi" in power["proposed_text"]
    assert "community_required:common.stat.power" in q.validate(power["source_text"],power["proposed_text"].replace("Power","sức mạnh"),**ctx(power))


def test_optimized_matchers_and_item_fingerprints_equal_full_scan_for_linked_titles():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ITEMS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
