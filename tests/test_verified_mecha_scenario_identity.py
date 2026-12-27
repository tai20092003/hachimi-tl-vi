from hashlib import sha256
from pathlib import Path
import json

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_mecha_scenario_identity import harden, MECHA_TEXT_KEYS, MECHA_LOCALIZE_KEYS
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.review_alias_prefilter import ReviewAliasPrefilter
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches, item_scoped_context_hash,
    load_locked_terms, load_community_terms,
)

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_mecha_scenario_identity.json").read_bytes())
ROWS=FIXTURE["rows"]

def ctx(r):return dict(source_path=r["source_path"],json_path=r["json_path"])

def find(*path):return next(r for r in ROWS if r["json_path"]==list(path))

def test_all_exact_pinned_mecha_name_scope_and_distinct_master_achievement():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS)==len({r["uid"] for r in ROWS})==65
    assert {tuple(r["json_path"]) for r in ROWS if r["canonical_target"]=="Mecha Umamusume"}=={tuple(k) for k in MECHA_TEXT_KEYS+MECHA_LOCALIZE_KEYS}
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        # Known pre-existing escaped-newline numeric extractor defect, not exempted
        # by this terminology patch. Separate W23 corrects native+semantic both.
        expected_native=["numeric_token_mismatch"] if r["json_path"]==["63","258"] else []
        assert q.validate(s,t,uid=r["uid"],**c)==expected_native,(r["json_path"],q.validate(s,t,**c))
        expected_semantic=["upper_bound_risk"] if r["json_path"]==["252","1094"] else expected_native
        assert semantic_guard_flags(s,t,**c)==expected_semantic
        assert structural_qa(s,t,**c)["passed"]
        assert verified_item_alias_spans(s,"common.world.umamusume",**c)==(r["mask_span"],)
        assert not verified_item_alias_spans(s+"！","common.world.umamusume",**c)
        assert not verified_item_alias_spans(s,"common.world.umamusume",source_path=c["source_path"],json_path=["other"])
        wrong=t.replace(r["canonical_target"],"Mã Nương máy móc")
        assert any(x.startswith(("community_required:","locked_term_required:")) for x in q.validate(s,wrong,**c))
    r=find("130","335")
    assert r["canonical_target"]=="Bậc Thầy Mecha Uma"
    assert r["mask_span"]=="机械赛马娘明星"
    assert verified_item_alias_spans(r["source_text"],"world.umamusume.shorthand.text130",**ctx(r))==(r["mask_span"],)
    assert "Mecha Umamusume" not in r["proposed_text"]
    r=find("252","1094")
    assert r["expected_count"]==r["source_text"].count("机械赛马娘")==2
    assert r["proposed_text"].count("Mecha Umamusume")==2
    assert not verified_item_alias_spans(r["source_text"].replace("机械赛马娘","机器人",1),"common.world.umamusume",**ctx(r))
    assert not harden(ROOT)
    name="harden_verified_mecha_scenario_identity"
    order=checked_order(ROOT)
    assert order.index("harden_verified_achievement_exchange_maiden")<order.index(name)
    assert name in COMPILE_AFTER

def test_bounded_mecha_scope_preserves_generic_world_and_other_keys():
    q=TranslationQualityGuard(ROOT/"glossary")
    r=find("65","320008")
    assert "community_required:common.world.umamusume" in q.validate(r["source_text"]+"！",r["proposed_text"],**ctx(r))
    assert "community_required:common.world.umamusume" in q.validate(r["source_text"],r["proposed_text"],source_path="text_data_dict.json",json_path=["65","99999999"])
    assert "community_required:common.world.umamusume" in q.validate("赛马娘","Mecha Umamusume",**ctx(r))
    # Same numeric IDs in other categories have independent semantics.
    assert not verified_item_alias_spans(r["source_text"],"common.world.umamusume",source_path="text_data_dict.json",json_path=["67","320008"])
    r=find("63","262")
    assert not structural_qa(r["source_text"],r["proposed_text"].replace("<color=#ff9900>","<color=#ffffff>",1),**ctx(r))["passed"]

def test_mecha_item_policy_prefilter_parity():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
