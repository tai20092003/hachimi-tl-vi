from pathlib import Path
from hashlib import sha256
import json

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_promo_brand_spark_scope import (
    harden,CINDERELLA_TARGET,BOSS_TARGET,COCOS_TARGET,PRAYER_SOURCE,PRAYER_TARGET,
)
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.translation_review_common import (
    semantic_guard_flags,locked_term_matches,community_term_matches,
    item_scoped_context_hash,load_locked_terms,load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_promo_brand_spark_scope.json").read_bytes())
ROWS=FIXTURE["rows"]
TARGETS={
    "product.cinderella_gray_bluray":CINDERELLA_TARGET,
    "product.boss_umamusume_campaign":BOSS_TARGET,
    "product.cocos_umamusume_campaign":COCOS_TARGET,
    "skill.red_desire.pure_prayer_holy_light.spark":PRAYER_TARGET,
}


def ctx(r):
    return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_fifteen_exact_actual_records_preserve_brand_and_approved_skill_title():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS)==len({r["uid"] for r in ROWS})==15
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert structural_qa(s,t,**x)["passed"]
        assert not q.validate(s,t,**x),r["json_path"]
        # Existing semantic review prioritization stays conservative for 无垢
        # in prayer title; no general or exact avoidance of review tripwires.
        assert semantic_guard_flags(s,t,**x)==r["expected_review_risks"]
        wrong=t.replace(TARGETS[r["new_scope_rule"]],"Mã Nương" if r["json_path"][0]=="64" else "Lời nguyện tinh khôi · Ánh sáng thánh khiết")
        assert "community_required:"+r["new_scope_rule"] in q.validate(s,wrong,**x)
        outside=dict(source_path=r["source_path"],json_path=[r["json_path"][0],"999999999"])
        assert "community_required:"+r["new_scope_rule"] not in q.validate(s,wrong,**outside)
        for ident in r.get("only_rule_ids",[]):
            assert verified_item_alias_spans(s,ident,**x)==(r["mask_span"],)
            assert not verified_item_alias_spans(s,ident,**outside)
            assert not verified_item_alias_spans(s+"!",ident,**x)
        if r["json_path"][0]=="64":
            assert "community_required:common.world.umamusume" in q.validate(s,t,**outside)
    assert not harden(ROOT)
    order=checked_order(ROOT)
    assert order.index("harden_verified_tutorial_veteran_manga")<order.index("harden_verified_promo_brand_spark_scope")
    assert "harden_verified_promo_brand_spark_scope" in COMPILE_AFTER


def test_volume_ranges_newline_identity_and_generic_umamusume_remain_strict():
    q=TranslationQualityGuard(ROOT/"glossary")
    for key,old,new in (("10086","Blu-ray 1","Blu-ray 2"),("10093","1～4","1～5"),("10094","1～7","1～8"),("10103","5～7","6～7")):
        r=next(r for r in ROWS if r["json_path"]==["64",key]);s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        bad=t.replace(old,new)
        assert "numeric_token_mismatch" in q.validate(s,bad,**x)
        assert "numeric_token_mismatch" in semantic_guard_flags(s,bad,**x)
        assert not structural_qa(s,t.replace("\\n"," "),**x)["passed"]
    assert "community_required:common.world.umamusume" in q.validate("赛马娘","Umamusume",source_path="text_data_dict.json",json_path=["64","10082"])
    for key in ("101361","901361"):
        assert not q.validate(PRAYER_SOURCE,PRAYER_TARGET,source_path="text_data_dict.json",json_path=["47",key])
        assert q.validate(PRAYER_SOURCE,"Lời nguyện tinh khôi · Ánh sáng thánh khiết",source_path="text_data_dict.json",json_path=["47",key])


def test_item_policy_matcher_parity_for_all_exact_records():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
