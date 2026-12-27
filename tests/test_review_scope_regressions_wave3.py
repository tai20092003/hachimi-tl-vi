import copy
import json
from pathlib import Path

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.review_finding_resolution import refresh_review_resolutions

ROOT = Path(__file__).resolve().parents[1]


def test_scoped_rushed_and_scout_preserve_real_context_and_not_profile_prose():
    guard = TranslationQualityGuard(ROOT / "glossary")
    def check(source, target, path, source_path="text_data_dict.json"):
        return guard.validate(source, target, source_path=source_path, json_path=path,
            key=path[0] if source_path=="localize_dict.json" else None)
    assert not check("签约赛马娘", "Mã Nương đã ký hợp đồng", ["175","1"])
    assert check("签约赛", "Đua ký kết", ["TeamBuilding408033"], "localize_dict.json")
    assert not check("签约赛", "Scout Race", ["TeamBuilding408033"], "localize_dict.json")
    assert not check("日本德比结束后・胜利与焦躁", "Sau Japanese Derby・chiến thắng và nôn nóng", ["174","1"])
    assert not check("在发生了焦躁的比赛中取得三次胜利。", "Giành chiến thắng ba lần trong cuộc đua có trạng thái Rushed.", ["131","8"])
    assert check("在发生了焦躁的比赛中取得三次胜利。", "Giành chiến thắng ba lần trong cuộc đua có trạng thái nôn nóng.", ["131","8"])


def test_verified_skill_family_locks_and_legacy_duplicate_agree():
    guard = TranslationQualityGuard(ROOT / "glossary")
    expected = {
        "居中焦躁":"Nôn nóng Late Surger",
        "追赶焦躁":"Nôn nóng End Closer",
        "领放焦躁":"Nôn nóng Front Runner",
        "先行焦躁":"Nôn nóng Pace Chaser",
        "弯道加速○":"Gia Tốc Khúc Cua○",
        "弯道加速×":"Gia Tốc Khúc Cua×",
        "汤守和心":"Tấm Lòng Người Giữ Suối Nóng",
        "汤守的和心":"Tấm Lòng Người Giữ Suối Nóng",
    }
    for source,target in expected.items():
        ctx = dict(source_path="text_data_dict.json", json_path=["147","1"])
        assert not guard.validate(source,target,**ctx), source
        assert guard.validate(source,"Tên sai",**ctx), source


def test_mixed_rushed_record_is_resolved_only_for_verified_evidence():
    ledger = json.loads((ROOT / "glossary/canonical_findings.json").read_bytes())
    finding = next(r for r in ledger["findings"] if r["finding_id"]=="cf-9c092ac1de779e91")
    assert refresh_review_resolutions(ROOT, {"findings":[copy.deepcopy(finding)]})["findings"][0]["canonical_resolution"]["layer"]=="context_guard"
    scenario = copy.deepcopy(finding)
    scenario["evidence"].append(dict(scenario["evidence"][0], json_path=["147","999"], source_text="焦躁"))
    assert not refresh_review_resolutions(ROOT, {"findings":[scenario]})["findings"][0]["canonical_resolution"]
    flustered = next(r for r in ledger["findings"] if r["finding_id"]=="cf-aca1270a92a8ffea")
    assert refresh_review_resolutions(ROOT, {"findings":[copy.deepcopy(flustered)]})["findings"][0]["canonical_resolution"]["target_vi"]=="Nôn nóng Late Surger"
