from pathlib import Path
from hashlib import sha256
import json

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)
from scripts.review_alias_prefilter import ReviewAliasPrefilter
from scripts.harden_verified_sympathy_found_you import harden
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER

ROOT=Path(__file__).resolve().parents[1]
PIN="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"


def rows(f,count):
    payload=json.loads((ROOT/"tests/fixtures"/f).read_bytes())
    assert payload["source_pin"]==PIN
    values=payload["rows"]
    assert len(values)==len({r["uid"] for r in values})==count
    for r in values:
        assert sha256(r["source_text"].encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(r["proposed_text"].encode()).hexdigest()==r["proposed_fingerprint"]
    return values


def ctx(r):
    return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_nine_exact_prose_alias_spans_preserve_named_stats_strategy_and_skill():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in rows("verified_w14_description_alias_spans.json",9):
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        for ident in r["only_rule_ids"]:
            assert verified_item_alias_spans(s,ident,**c)==(r["mask_span"],)
        assert not verified_item_alias_spans(s,"unrelated.rule",**c)
        assert structural_qa(s,t,**c)["passed"]
        assert not q.validate(s,t,**c),r["json_path"]
        # Conservative review-only semantic tripwire remains unchanged for
        # 无法 and the two occurrences of character name 无声铃鹿.
        expected=["absence_risk"] if r["json_path"][1] in ("300021","300091") else []
        assert semantic_guard_flags(s,t,**c)==expected
        for bad_source,bad_ctx in ((s+"!",c),(s,dict(source_path=r["source_path"],json_path=["48","999999999"]))):
            for ident in r["only_rule_ids"]:
                assert not verified_item_alias_spans(bad_source,ident,**bad_ctx)
            assert any(f.endswith(":"+ident) for f in q.validate(bad_source,t,**bad_ctx) for ident in r["only_rule_ids"])
    true_rules=[
        ("力量属性","Sức mạnh","community_required:common.stat.power"),
        ("领跑","Dẫn đầu","community_required:common.style.front_runner"),
        ("跑法","Lối chạy","community_required:common.style"),
        ("压倒","Lấn át","locked_term_required:reviewed.skill_name.587b8bd67ae6"),
    ]
    for s,t,flag in true_rules:
        assert flag in q.validate(s,t,source_path="text_data_dict.json",json_path=["48","999"])


def test_nineteen_exact_title_contexts_not_collapsed_or_broadened():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in rows("verified_w14_skill_title_contexts.json",19):
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        assert structural_qa(s,t,**c)["passed"]
        assert not q.validate(s,t,**c),r["json_path"]
        assert semantic_guard_flags(s,t,**c)==r["expected_review_risks"]
        wrong={"Đồng Cảm":"Kết Nối","Kết Nối":"Đồng Cảm","…found you.":"...Bắt được bạn rồi."}[r["title"]]
        flags=q.validate(s,t.replace(r["title"],wrong),**c)
        assert any(f.startswith(("locked_term_required:","community_required:")) for f in flags),r["json_path"]
    assert not q.validate("『相信』“同调”","『Tin tưởng』“đồng điệu”",source_path="text_data_dict.json",json_path=["260","1105"])
    # Rejected-target memory is uid scoped. The three reviewed titles sharing this
    # source legitimately reject the literal wording, so the control names its own uid.
    assert not q.validate("...抓到你了。","...Bắt được bạn rồi.",uid="zhcn:unrelated-control-181-999",source_path="text_data_dict.json",json_path=["181","999"])
    assert not harden(ROOT)
    order=checked_order(ROOT)
    assert order.index("harden_verified_lucky_seven_titles")<order.index("harden_verified_sympathy_found_you")
    assert "harden_verified_sympathy_found_you" in COMPILE_AFTER


def test_item_prefilter_uses_same_hardened_match_and_policy_fingerprint():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in rows("verified_w14_description_alias_spans.json",9)+rows("verified_w14_skill_title_contexts.json",19):
        s,t,x=r["source_text"],r["proposed_text"],ctx(r)
        lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
