from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_tutorial_veteran_manga import (
    harden,VETERAN_SOURCE,VETERAN_TARGET,MANGA_SOURCE,MANGA_TARGET,
)
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_tutorial_veteran_manga.json").read_bytes())
ROWS=FIXTURE["rows"]


def ctx(r):
    return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_four_exact_pinned_tutorial_and_manga_product_records():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS)==len({r["uid"] for r in ROWS})==4
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert structural_qa(s,t,**x)["passed"]
        assert not q.validate(s,t,**x),r["json_path"]
        assert not semantic_guard_flags(s,t,**x)
        for ident in r["only_rule_ids"]:
            assert verified_item_alias_spans(s,ident,**x)==(r["mask_span"],)
            assert not verified_item_alias_spans(s+"!",ident,**x)
        wanted=VETERAN_TARGET if r["json_path"][0]=="63" else MANGA_TARGET
        bad=t.replace(wanted,"Mã Nương")
        assert "community_required:"+r["new_scope_rule"] in q.validate(s,bad,**x)
        outside=dict(source_path=r["source_path"],json_path=[r["json_path"][0],"999999999"])
        for ident in r["only_rule_ids"]:assert not verified_item_alias_spans(s,ident,**outside)
        assert "community_required:"+r["new_scope_rule"] not in q.validate(s,bad,**outside)
    assert not harden(ROOT)
    order=checked_order(ROOT)
    assert order.index("harden_verified_skill_pair_consistency")<order.index("harden_verified_tutorial_veteran_manga")
    assert "harden_verified_tutorial_veteran_manga" in COMPILE_AFTER


def test_generic_umamusume_and_numeric_format_stay_strict_with_compounds():
    q=TranslationQualityGuard(ROOT/"glossary")
    r=next(r for r in ROWS if r["json_path"]==["63","357"])
    s,t,x=r["source_text"],r["proposed_text"],ctx(r)
    # The same source row still contains two unmasked generic 赛马娘 mentions.
    assert "community_required:common.world.umamusume" in q.validate(s,t.replace("Mã Nương","Veteran Umamusume"),**x)
    assert "numeric_token_mismatch" in q.validate(s,t.replace("18","19"),**x)
    assert not structural_qa(s,t.replace("<color=#ff9900>","<color=#ffffff>",1),**x)["passed"]
    r=next(r for r in ROWS if r["json_path"]==["63","359"])
    x=ctx(r)
    assert "community_required:common.world.umamusume" in q.validate(r["source_text"]+"!",r["proposed_text"],**x)
    assert "community_required:common.world.umamusume" in q.validate("赛马娘","Veteran Umamusume",**x)
    for key,number,other in (("10010","5","6"),("10013","6","5")):
        r=next(r for r in ROWS if r["json_path"]==["64",key]);s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        assert MANGA_SOURCE in s and MANGA_TARGET in t
        assert "numeric_token_mismatch" in q.validate(s,t.replace("tập "+number,"tập "+other),**x)
        assert not structural_qa(s,t.replace("\\n"," "),**x)["passed"]


def test_item_policy_matcher_parity_for_four_contexts():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
