from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from hachimi_tl_vi.verified_named_label_semantics import verified_named_label_semantic_source
from scripts.harden_verified_achievement_exchange_maiden import harden
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.review_alias_prefilter import ReviewAliasPrefilter
from scripts.translation_review_common import (
    semantic_guard_flags, locked_term_matches, community_term_matches,
    item_scoped_context_hash, load_locked_terms, load_community_terms,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/verified_achievement_exchange_maiden.json").read_bytes())
ROWS = FIXTURE["rows"]


def ctx(r):
    return dict(source_path=r["source_path"], json_path=r["json_path"])


def find(file, *key):
    return next(r for r in ROWS if r["source_path"] == file and r["json_path"] == list(key))


def test_all_490_native_semantic_and_structural_source_pinned_contexts():
    assert FIXTURE["source_pin"] == "e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS) == len({r["uid"] for r in ROWS}) == 490
    counts = Counter(r["scope_rule"] for r in ROWS)
    assert sum(n for k, n in counts.items() if k.startswith("race.ui.maiden")) == 466
    assert counts["race.ui.maiden.junior"] == 157
    assert counts["race.ui.maiden.classic"] == 242
    assert counts["race.ui.maiden"] == 59
    assert counts["race.ui.maiden.localize_exact"] == 4
    assert counts["race.ui.maiden.tutorial_text"] == 1
    assert counts["race.ui.maiden.tutorial_hashed"] == 3
    q = TranslationQualityGuard(ROOT / "glossary")
    for r in ROWS:
        s, t, c = r["source_text"], r["proposed_text"], ctx(r)
        assert sha256(s.encode()).hexdigest() == r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest() == r["proposed_fingerprint"]
        assert not q.validate(s, t, uid=r["uid"], **c), (r["uid"], q.validate(s, t, **c))
        expected_semantic = ["absence_risk"] if ".tutorial_" in r["scope_rule"] else []
        assert semantic_guard_flags(s, t, **c) == expected_semantic, r["uid"]
        assert structural_qa(s, t, **c)["passed"], r["uid"]
        wrong = t.replace(r["canonical_target"], "Tên khác")
        issue = q.validate(s, wrong, **c)
        assert any(x.startswith(("locked_term_required:", "community_required:")) for x in issue), (r["uid"], issue)
        if r.get("semantic_mask"):
            assert verified_named_label_semantic_source(s, wrong, **c) == s
            assert verified_named_label_semantic_source(s + "!", t, **c) == s + "!"
            assert verified_named_label_semantic_source(s, t, source_path=c["source_path"], json_path=["unverified"]) == s
        for ident in r["proposed_mask_rules"]:
            assert verified_item_alias_spans(s, ident, **c) == (r["proposed_mask_span"],)
            assert not verified_item_alias_spans(s + "!", ident, **c)
            assert not verified_item_alias_spans(s, ident, source_path=c["source_path"], json_path=["other"])
    assert not harden(ROOT)
    order = checked_order(ROOT)
    name = "harden_verified_achievement_exchange_maiden"
    assert order.index("harden_verified_race_mechanics") < order.index(name)
    assert name in COMPILE_AFTER


def test_genuine_race_skill_and_campaign_prose_not_masked():
    q = TranslationQualityGuard(ROOT / "glossary")
    r = find("text_data_dict.json", "64", "19")
    assert "community_required:common.world.umamusume" in q.validate(
        r["source_text"] + "!", r["proposed_text"], **ctx(r))
    r = find("text_data_dict.json", "65", "100501")
    assert "community_required:common.style.front_runner" in q.validate(
        r["source_text"] + "!", r["proposed_text"], **ctx(r))
    r = find("text_data_dict.json", "65", "100608")
    assert "locked_term_required:race.generic" in q.validate(
        r["source_text"], r["proposed_text"], source_path="text_data_dict.json", json_path=["128","1025"])
    r = find("text_data_dict.json", "65", "100644")
    assert "community_required:common.skill.generic" in q.validate(
        r["source_text"] + "！", r["proposed_text"], **ctx(r))
    assert "increase_direction_risk" in semantic_guard_flags(
        r["source_text"] + "，提升速度", r["proposed_text"], **ctx(r))
    assert "not_yet_risk" in semantic_guard_flags(
        "经典级未冠赛", "Classic Maiden", source_path="text_data_dict.json", json_path=["47","900001"])
    assert "not_yet_risk" in semantic_guard_flags("尚未进行比赛", "Đã thi đấu")
    assert "increase_direction_risk" in semantic_guard_flags("提升技能等级", "Skill giảm cấp")


def test_tutorials_preserve_real_absence_numeric_and_runtime_markup():
    q = TranslationQualityGuard(ROOT / "glossary")
    r = find("text_data_dict.json", "63", "48")
    s,t,c = r["source_text"],r["proposed_text"],ctx(r)
    assert semantic_guard_flags(s,t,**c)==["absence_risk"]
    assert "numeric_token_mismatch" in q.validate(s,t.replace("1","2",1),**c)
    assert "numeric_token_mismatch" in semantic_guard_flags(s,t.replace("1","2",1),**c)
    assert not structural_qa(s,t.replace("#ff9900","#ffffff",1),**c)["passed"]
    assert not structural_qa(s,t.replace("\\n"," ",1),**c)["passed"]
    h=find("hashed_dict.json","3202078309135828321")
    assert not structural_qa(h["source_text"],h["proposed_text"].replace("\n"," ",1),**ctx(h))["passed"]


def test_item_matcher_prefilter_parity_all_490():
    locked,community=load_locked_terms(ROOT),load_community_terms(ROOT)
    lp,cp=ReviewAliasPrefilter(locked,"zh_cn"),ReviewAliasPrefilter(community,"source_aliases")
    for r in ROWS:
        s,t,c=r["source_text"],r["proposed_text"],ctx(r)
        l,k=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,locked,**c)==locked_term_matches(s,t,l,**c)
        assert community_term_matches(None,s,t,community,**c)==community_term_matches(None,s,t,k,**c)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=locked,community_terms=community,**c)==item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=k,**c)
