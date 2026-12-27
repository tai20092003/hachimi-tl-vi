from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_race_mechanics import harden
from scripts.replay_verified_hardeners import checked_order, COMPILE_AFTER
from scripts.translation_review_common import semantic_guard_flags, locked_term_matches, community_term_matches, item_scoped_context_hash, load_locked_terms, load_community_terms
from scripts.review_alias_prefilter import ReviewAliasPrefilter

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/"tests/fixtures/verified_race_mechanics.json").read_bytes())
ROWS=FIXTURE["rows"]


def context(r):return dict(source_path=r["source_path"],json_path=r["json_path"])


def test_ten_exact_jp_race_mechanics_and_no_new_semantic_risks():
    assert FIXTURE["source_pin"]=="e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS)==len({r["uid"] for r in ROWS})==10
    assert Counter(r["rule_id"] for r in ROWS)=={"race.mechanic.dueling":6,"race.mechanic.furlong.2":1,"race.mechanic.furlong.3":1,"race.mechanic.furlong.4":2}
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,c=r["source_text"],r["proposed_text"],context(r)
        assert sha256(s.encode()).hexdigest()==r["source_fingerprint"]
        assert sha256(t.encode()).hexdigest()==r["proposed_fingerprint"]
        assert not q.validate(s,t,**c),r["json_path"]
        assert structural_qa(s,t,**c)["passed"],r["json_path"]
        # The prior semantic checker conservatively flags quoted Skill 無二
        # as absence; this existing behavior is not changed or weakened.
        assert semantic_guard_flags(s,t,**c)==(["absence_risk"] if r["json_path"]==["48","101201"] else []),r["json_path"]
    assert not harden(ROOT)
    assert checked_order(ROOT).index("harden_verified_linked_skill_titles")<checked_order(ROOT).index("harden_verified_race_mechanics")
    assert "harden_verified_race_mechanics" in COMPILE_AFTER


def test_exact_source_context_and_preservation_of_numbers_style_restrictions():
    q=TranslationQualityGuard(ROOT/"glossary")
    for r in ROWS:
        s,t,c=r["source_text"],r["proposed_text"],context(r);rule=r["rule_id"]
        if rule.endswith("dueling"):
            wrong=t.replace("Dueling","tranh đua")
            if "200m" in s:
                assert "numeric_token_mismatch" in q.validate(s,t.replace("200m","300m"),**c)
        else:
            n=rule[-1];wrong=t.replace("furlong thứ", "đợt thứ")
            assert "numeric_token_mismatch" in q.validate(s,t.replace("furlong thứ "+n,"furlong thứ 9"),**c)
        assert "community_required:"+rule in q.validate(s,wrong,**c)
        assert "community_required:"+rule not in q.validate(s,wrong,source_path="other.json",json_path=c["json_path"])
        assert "community_required:"+rule not in q.validate(s,wrong,source_path=c["source_path"],json_path=["48","99999999"])
        if "＜Sprint＞" in t:
            assert "community_required:common.distance.sprint" in q.validate(s,t.replace("＜Sprint＞","＜Mile＞"),**c)
        if "＜Front Runner/Pace Chaser＞" in t:
            assert "community_required:common.style.front_runner" in q.validate(s,t.replace("Front Runner","End Closer"),**c)
        if "＜Late Surger/End Closer＞" in t:
            assert "community_required:common.style.late_surger" in q.validate(s,t.replace("Late Surger","Pace Chaser"),**c)


def test_actual_context_fingerprints_and_matcher_parity():
    l,c=load_locked_terms(ROOT),load_community_terms(ROOT);lp,cp=ReviewAliasPrefilter(l,"zh_cn"),ReviewAliasPrefilter(c,"source_aliases")
    for r in ROWS:
        s,t,x=r["source_text"],r["proposed_text"],context(r);lc,cc=lp.candidates(s),cp.candidates(s)
        assert locked_term_matches(s,t,l,**x)==locked_term_matches(s,t,lc,**x)
        assert community_term_matches(None,s,t,c,**x)==community_term_matches(None,s,t,cc,**x)
        assert item_scoped_context_hash(key=None,source=s,locked_terms=l,community_terms=c,**x)==item_scoped_context_hash(key=None,source=s,locked_terms=lc,community_terms=cc,**x)
