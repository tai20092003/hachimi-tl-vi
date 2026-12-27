from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.numeric_unit_identity import is_verified_unit_scope, verified_unit_equivalence
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_global_costume_titles import harden
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_w15_profile_costume_contexts.json").read_bytes())
ROWS=FIXTURE["rows"]


def ctx(r):
    return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_exact_seven_actual_profile_food_and_costume_records():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS)==len({r["uid"] for r in ROWS})==7
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert structural_qa(s,t,**c)["passed"]
        assert not q.validate(s,t,**c),r["json_path"]
        assert semantic_guard_flags(s,t,**c)==(["absence_risk"] if r["json_path"]==["163","1007"] else [])
    assert not harden(ROOT)
    assert "harden_verified_global_costume_titles" in COMPILE_AFTER
    order=checked_order(ROOT)
    assert order.index("harden_verified_sympathy_found_you")<order.index("harden_verified_global_costume_titles")


def test_actual_character_identity_and_stat_aliases_fail_closed():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        if not r.get("mask_span"):continue
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        for ident in r["only_rule_ids"]:
            assert verified_item_alias_spans(s,ident,**c)==(r["mask_span"],)
        for bad_source,bad_ctx in (
            (s+"!",c),
            (s,dict(source_path=r["source_path"],json_path=[r["json_path"][0],"999999999"])),
        ):
            for ident in r["only_rule_ids"]:
                assert not verified_item_alias_spans(bad_source,ident,**bad_ctx)
            flags=q.validate(bad_source,t,**bad_ctx)
            if r["json_path"][1]=="105602":
                assert "character_name_required:1083" in flags
                assert "locked_term_required:character.symboli_kris_s" in flags
            else:
                assert any(f.endswith(":"+ident) for f in flags for ident in r["only_rule_ids"])
    # Real identity, literal track surface and stat labels remain unchanged.
    x=dict(source_path="text_data_dict.json",json_path=["48","999"])
    assert "character_name_required:1083" in q.validate("吉兆","Điềm lành",**x)
    assert "community_required:common.surface.turf.zhcn" in q.validate("草地","Đồng cỏ",**x)
    assert "community_required:common.stat.power" in q.validate("力量","Sức mạnh",**x)
    for r in ROWS:
        if r["json_path"][1]=="105602":
            assert any(f.startswith("locked_term_required:reviewed.trainee_card") for f in q.validate(r["source_text"],r["proposed_text"].replace("Lucky Tidings","Lucky Fortune"),**ctx(r)))


def test_lexical_four_brand_only_in_exact_full_name_and_title():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        if r["json_path"][1]!="104601":continue
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert is_verified_unit_scope(s,**c)
        assert verified_unit_equivalence(s,t,**c)
        for wrong in (t.replace("4EVER","5EVER"),t.replace("4EVER","FOREVER"),t+" 2",t.replace("4EVER","44EVER")):
            assert not verified_unit_equivalence(s,wrong,**c)
            assert "numeric_token_mismatch" in q.validate(s,wrong,**c)
            assert "numeric_token_mismatch" in semantic_guard_flags(s,wrong,**c)
        wrong_scope=dict(source_path=r["source_path"],json_path=[r["json_path"][0],"999"])
        assert not is_verified_unit_scope(s,**wrong_scope)
        assert "numeric_token_mismatch" in q.validate(s,t,**wrong_scope)
        assert "numeric_token_mismatch" in semantic_guard_flags(s,t,**wrong_scope)
        assert not is_verified_unit_scope(s+"!",**c)
    x=dict(source_path="text_data_dict.json",json_path=["5","104601"])
    assert "numeric_token_mismatch" in q.validate("4次","5 lần",**x)


def test_item_matcher_and_fingerprint_parity():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
