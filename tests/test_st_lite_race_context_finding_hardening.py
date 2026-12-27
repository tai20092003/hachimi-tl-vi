import copy
import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.review_finding_resolution import refresh_review_resolutions

ROOT=Path(__file__).resolve().parents[1]


def test_distinct_character_and_race_identities_preserve_both_in_mixed_context():
    guard=TranslationQualityGuard(ROOT/"glossary")
    event=dict(source_path="text_data_dict.json",json_path=["181","501025422"])
    assert not guard.validate("圣烈特纪念结束后・灵感","Sau St. Lite Kinen・cảm hứng",**event)
    assert guard.validate("圣烈特纪念结束后・灵感","Sau Saint Lite Kinen・cảm hứng",**event)
    assert not guard.validate("圣列特纪念","St. Lite Kinen",source_path="text_data_dict.json",json_path=["111","62"])
    assert not guard.validate("圣列特纪念","St. Lite Kinen",source_path="hashed_dict.json",json_path=["10018063918181406584"])
    assert not guard.validate("圣列特","Saint Lite",source_path="text_data_dict.json",json_path=["6","9046"])
    assert guard.validate("圣列特","St. Lite Kinen",source_path="text_data_dict.json",json_path=["6","9046"])
    mixed="圣列特在圣烈特纪念"
    assert guard.validate(mixed,"Tham gia St. Lite Kinen",**event)
    assert not guard.validate(mixed,"Saint Lite tham gia St. Lite Kinen",**event)


def test_actual_historical_race_findings_only_resolve_with_supported_evidence():
    ledger=json.loads((ROOT/"glossary/canonical_findings.json").read_bytes())
    rows={r["finding_id"]: r for r in ledger["findings"]}
    for key in ("cf-6b9b893796ef90b5","cf-f5747cdfbd135ea9","cf-feec30790d428722"):
        item=copy.deepcopy(rows[key])
        assert refresh_review_resolutions(ROOT,{"findings":[item]})["findings"][0]["canonical_resolution"]["target_vi"]=="St. Lite Kinen"
    item=copy.deepcopy(rows["cf-f5747cdfbd135ea9"])
    item["evidence"].append(dict(item["evidence"][0], source_text="圣列特",json_path=["6","9046"]))
    assert refresh_review_resolutions(ROOT,{"findings":[item]})["findings"][0]["canonical_resolution"] is None
