from pathlib import Path
import hashlib
import json

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.term_alias_mask import mask_alias_occurrences
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import (
    community_term_matches, item_scoped_context_hash, load_community_terms,
    load_locked_terms, locked_term_matches, semantic_guard_flags,
)

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_item_alias_spans.json").read_bytes())


def _ctx(row):
    return dict(source_path=row["source_path"],json_path=row["json_path"])


def test_exact_31_description_and_condition_records_pass_all_gates():
    guard=TranslationQualityGuard(ROOT/"glossary");locked=load_locked_terms(ROOT);community=load_community_terms(ROOT)
    rows=FIXTURE["rows"]
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(rows)==len({r["uid"] for r in rows})==31
    for row in rows:
        s,t,ctx=row["source_text"],row["proposed_text"],_ctx(row)
        assert hashlib.sha256(s.encode()).hexdigest()==row["source_fingerprint"]
        assert hashlib.sha256(t.encode()).hexdigest()==row["proposed_fingerprint"]
        for ident in row["only_rule_ids"]:
            assert verified_item_alias_spans(s,ident,**ctx)==(row["mask_span"],)
        assert not verified_item_alias_spans(s,"unrelated.rule",**ctx)
        assert structural_qa(s,t,**ctx)["passed"],row["json_path"]
        assert not guard.validate(s,t,**ctx),row["json_path"]
        assert not semantic_guard_flags(s,t,**ctx),row["json_path"]
        ids=set(row["only_rule_ids"]);ls=[x for x in locked if x["id"] in ids];cs=[x for x in community if x["id"] in ids]
        assert ls and cs
        assert not locked_term_matches(s,t,ls,**ctx)
        assert not community_term_matches(None,s,t,cs,**ctx)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=ls,community_terms=cs,**ctx) is None


def test_wrong_key_or_changed_source_never_enables_mask():
    guard=TranslationQualityGuard(ROOT/"glossary");locked=load_locked_terms(ROOT);community=load_community_terms(ROOT)
    for row in FIXTURE["rows"]:
        s,t,ctx=row["source_text"],row["proposed_text"],_ctx(row)
        wrong=dict(source_path=ctx["source_path"],json_path=[ctx["json_path"][0],"999999999"])
        for ident in row["only_rule_ids"]:
            assert not verified_item_alias_spans(s,ident,**wrong)
            assert not verified_item_alias_spans(s+"!",ident,**ctx)
        for bad_source,bad_ctx in ((s,wrong),(s+"!",ctx)):
            flags=guard.validate(bad_source,t,**bad_ctx)
            ids=set(row["only_rule_ids"]);ls=[x for x in locked if x["id"] in ids];cs=[x for x in community if x["id"] in ids]
            assert any(f.endswith(":"+ident) for f in flags for ident in ids)
            assert item_scoped_context_hash(key=None,source=bad_source,locked_terms=ls,community_terms=cs,**bad_ctx) is not None
            for term in ls+cs:
                assert mask_alias_occurrences(bad_source,term,**bad_ctx)==mask_alias_occurrences(bad_source,term)


def test_six_real_end_closer_strategy_records_and_generic_game_rules_stay_strict():
    guard=TranslationQualityGuard(ROOT/"glossary");community=load_community_terms(ROOT)
    rows=FIXTURE["genuine_end_closer_negatives"];assert len(rows)==6
    for r in rows:
        s,ctx=r["source_text"],_ctx(r)
        assert hashlib.sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert "community_required:common.style.end_closer" in guard.validate(s,"Vượt đối thủ",**ctx)
        assert any(x["id"]=="common.style.end_closer" and not x["accepted_present"] for x in community_term_matches(None,s,"Vượt đối thủ",community,**ctx))
    for s,t,flag in [
        ("长距离","Cự ly xa","community_required:common.distance.long"),
        ("领放","Dẫn đầu","community_required:common.style.front_runner"),
        ("跑法","Cách chạy","community_required:common.style"),
        ("力量","Sức mạnh","community_required:common.stat.power"),
    ]:
        assert flag in guard.validate(s,t,source_path="text_data_dict.json",json_path=["5","999"])


def test_actual_plan_prefilter_and_full_matcher_agree_for_all_verified_items():
    from scripts.review_alias_prefilter import ReviewAliasPrefilter
    locked=load_locked_terms(ROOT);community=load_community_terms(ROOT)
    lp=ReviewAliasPrefilter(locked,"zh_cn");cp=ReviewAliasPrefilter(community,"source_aliases")
    for r in FIXTURE["rows"]:
        s,t,ctx=r["source_text"],r["proposed_text"],_ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,locked,**ctx)==locked_term_matches(s,t,lc,**ctx)
        assert community_term_matches(None,s,t,community,**ctx)==community_term_matches(None,s,t,cc,**ctx)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=locked,community_terms=community,**ctx)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**ctx)
