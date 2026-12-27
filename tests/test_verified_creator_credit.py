import json
from pathlib import Path

import pytest
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.harden_verified_creator_credit_finding import CREATORS, harden
from scripts.apply_terminology_reviews import apply_reviews
from scripts.review_finding_resolution import refresh_review_resolutions

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("source,target,url,identity", CREATORS)
def test_verified_credit_spelling_required_only_in_music_credit(source, target, url, identity):
    guard = TranslationQualityGuard(ROOT / "glossary")
    context = dict(source_path="text_data_dict.json", json_path=["17", "9999"])
    assert not guard.validate("作词：" + source, "Lời: " + target, **context)
    assert guard.validate("作词：" + source, "Lời: " + source, **context)
    other = guard.validate("作词：" + source, "Lời: " + source, source_path="text_data_dict.json", json_path=["18", "9999"])
    assert not any("credit17" in error or "locked_term_required" in error for error in other)


def test_creator_hardening_is_idempotent_and_closes_matching_evidence(tmp_path):
    glossary = tmp_path / "glossary"
    glossary.mkdir()
    for name, key in (("ui_community_terms.json", "terms"), ("terminology_reviews.json", "decisions"), ("term_registry.json", "terms")):
        (glossary / name).write_text(json.dumps({key: []}), encoding="utf-8")
    assert harden(tmp_path)
    assert not harden(tmp_path)
    reg = json.loads((glossary / "term_registry.json").read_bytes())
    reviews = json.loads((glossary / "terminology_reviews.json").read_bytes())
    reg, _ = apply_reviews(reg, reviews)
    (glossary / "term_registry.json").write_text(json.dumps(reg), encoding="utf-8")
    source, target, _, _ = CREATORS[0]
    item = {
        "finding_id": "fixture", "status": "open",
        "source_zh_cn": source, "match_mode": "contains",
        "source_paths": ["text_data_dict.json"], "key_exact": [], "json_path_prefixes": [],
        "evidence": [{"source_path":"text_data_dict.json", "json_path":["17","9999"], "source_text":"作词：" + source, "current_text":source}],
        "suggested_targets_vi": [],
    }
    assert refresh_review_resolutions(tmp_path, {"findings": [item]})["findings"][0]["canonical_resolution"]["target_vi"] == target
    item["evidence"].append(dict(item["evidence"][0], json_path=["18","100"]))
    assert not refresh_review_resolutions(tmp_path, {"findings": [item]})["findings"][0]["canonical_resolution"]
