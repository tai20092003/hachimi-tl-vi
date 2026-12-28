import copy
import json
from pathlib import Path
import shutil

from scripts.harden_dec28_exact_residual_scopes import harden
from scripts.resolve_context_guard_findings import resolve

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads('[{"finding_id": "cf-c90fbb5e568c6224", "source_path": "text_data_dict.json", "json_path": ["131", "352"], "source_text": "以非第2人气以下的身份赢得皋月赏，并以第1人气的身份出战菊花赏，同时赢得日本德比、宝冢纪念（古马级）、天皇赏（秋）（古马级）、日本杯（古马级）"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "14"], "source_text": "札幌・函馆的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "15"], "source_text": "福岛・新潟・盛岡的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "16"], "source_text": "中山・船桥的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "17"], "source_text": "京都・阪神的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "18"], "source_text": "小仓的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-b9e21b82a4226ede", "source_path": "text_data_dict.json", "json_path": ["143", "22"], "source_text": "川崎的比赛获胜的话\\\\n能够与粉丝再会，获得力量"}, {"finding_id": "cf-6ee0a4a0ab083d35", "source_path": "text_data_dict.json", "json_path": ["147", "2033801"], "source_text": "加速领放架势"}, {"finding_id": "cf-6ee0a4a0ab083d35", "source_path": "text_data_dict.json", "json_path": ["147", "2033802"], "source_text": "加速领放架势"}, {"finding_id": "cf-6ee0a4a0ab083d35", "source_path": "text_data_dict.json", "json_path": ["147", "2033803"], "source_text": "加速领放架势"}, {"finding_id": "cf-0d086fecdb53c3ca", "source_path": "text_data_dict.json", "json_path": ["150", "30286"], "source_text": "吉兆招福巧克力来福"}, {"finding_id": "cf-f41a24989f2365bf", "source_path": "text_data_dict.json", "json_path": ["171", "1513"], "source_text": "目标比赛回合干劲上佳时与马娘对话"}, {"finding_id": "cf-cc6545ba285169a4", "source_path": "text_data_dict.json", "json_path": ["171", "1514"], "source_text": "目标比赛回合干劲不佳时与马娘对话"}, {"finding_id": "cf-89e6aa7d2ef841e1", "source_path": "text_data_dict.json", "json_path": ["171", "1515"], "source_text": "目标比赛回合干劲极差时与马娘对话"}, {"finding_id": "cf-f41a24989f2365bf", "source_path": "text_data_dict.json", "json_path": ["171", "1516"], "source_text": "干劲上佳时与马娘对话"}, {"finding_id": "cf-021b935888ad729a", "source_path": "text_data_dict.json", "json_path": ["171", "1518"], "source_text": "干劲稍差时与马娘对话"}, {"finding_id": "cf-4b280807840bff2b", "source_path": "text_data_dict.json", "json_path": ["172", "10030301"], "source_text": "速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子"}, {"finding_id": "cf-4b280807840bff2b", "source_path": "text_data_dict.json", "json_path": ["172", "10030302"], "source_text": "速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子"}, {"finding_id": "cf-4b280807840bff2b", "source_path": "text_data_dict.json", "json_path": ["172", "10030303"], "source_text": "速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子"}, {"finding_id": "cf-ba37596be5f5c189", "source_path": "localize_dict.json", "json_path": ["ScheduleBook408080"], "source_text": "每日赛中最后获胜的比赛/马娘\\n将被显示"}, {"finding_id": "cf-accc1d30a0c3825e", "source_path": "localize_dict.json", "json_path": ["ScheduleBook408081"], "source_text": "每日传奇赛中最后获胜的比赛/马娘\\n将被显示"}, {"finding_id": "cf-58a3efeaa1e7aa33", "source_path": "localize_dict.json", "json_path": ["Shop626012"], "source_text": "※关于取消合约的详细步骤，请在应用内“购买宝石/其他”页面\\n查看马娘订阅商品详情画面。"}, {"finding_id": "cf-bdcf5c2b6988e9de", "source_path": "localize_dict.json", "json_path": ["SingleMode0420"], "source_text": "无法在未冠状态下继续育成。\\n在比赛中获胜来提高段位吧。"}, {"finding_id": "cf-9c015a909d53fcff", "source_path": "localize_dict.json", "json_path": ["SingleMode0422"], "source_text": "处于未冠段位无法参加目标比赛。\\n在比赛中获胜来提高段位吧。"}, {"finding_id": "cf-b877d250ec885da0", "source_path": "localize_dict.json", "json_path": ["SingleMode418010"], "source_text": "一键取消比赛预约"}, {"finding_id": "cf-e2b4ee83dcfe7250", "source_path": "localize_dict.json", "json_path": ["SingleMode418011"], "source_text": "要一键取消以上比赛的预约吗？"}, {"finding_id": "cf-0567370b6b932326", "source_path": "localize_dict.json", "json_path": ["SingleMode418014"], "source_text": "请选择要一键取消预约的比赛"}, {"finding_id": "cf-5ecc43bad2d7a505", "source_path": "localize_dict.json", "json_path": ["SingleModeScenarioRamen619110"], "source_text": "超盛况"}]')


def test_exact_residual_scopes_and_foreign_evidence(tmp_path):
    shutil.copytree(ROOT / "glossary", tmp_path / "glossary")
    harden(tmp_path)
    assert not harden(tmp_path)

    findings = {}
    for row in ROWS:
        item = dict(row)
        fid = item.pop("finding_id")
        findings.setdefault(
            fid, {"finding_id": fid, "status": "open", "canonical_resolution": None, "evidence": []}
        )["evidence"].append(item)
    ledger = {"findings": list(findings.values())}
    assert len(ledger["findings"]) == 18
    assert resolve(tmp_path, ledger=ledger)
    assert all(finding["canonical_resolution"] for finding in ledger["findings"])
    assert not resolve(tmp_path, ledger=ledger)

    for finding in ledger["findings"]:
        for key, value in (("source_path", "other.json"), ("json_path", ["0", "0"]), ("source_text", "invalid")):
            broken = copy.deepcopy(finding)
            broken["evidence"].append(dict(broken["evidence"][0], **{key: value}))
            assert resolve(tmp_path, ledger={"findings": [broken]})
            assert broken["canonical_resolution"] is None


def test_cat67_scenario_missions_are_exact_and_do_not_mask_outside_role(tmp_path):
    from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans
    from scripts.translation_review_common import community_term_matches, load_community_terms

    shutil.copytree(ROOT / "glossary", tmp_path / "glossary")
    harden(tmp_path)
    terms = load_community_terms(tmp_path)
    food_id = "scenario.daihoushokusai.short.missions"
    mecha_id = "scenario.mecha.named_identity.missions_exact"
    food = "【每日任务】在丰食祭篇中完成1次育成"
    mecha = "【每日任务】在机械赛马娘篇中完成1次育成"

    def matches(source, path, source_path="text_data_dict.json"):
        return {row["id"]: row for row in community_term_matches(
            None, source, "Scenario Daihoushokusai / Scenario Mecha Umamusume", terms,
            source_path=source_path, json_path=path,
        )}

    for key in range(2200179, 2200206, 2):
        assert matches(food, ["67", str(key)])[food_id]["accepted_present"]
        assert food_id not in matches(food, ["66", str(key)])
        assert food_id not in matches(food, ["67", str(key)], "localize_dict.json")
        assert mecha_id not in matches(mecha, ["67", str(key)])
    for key in range(2200216, 2200237, 2):
        path = ["67", str(key)]
        assert matches(mecha, path)[mecha_id]["accepted_present"]
        assert "common.world.umamusume" not in matches(mecha, path)
        assert mecha_id not in matches(mecha, ["66", str(key)])
        assert food_id not in matches(food, path)
        for term in ("world.umamusume", "common.world.umamusume"):
            assert verified_item_alias_spans(mecha, term, source_path="text_data_dict.json", json_path=path) == ("机械赛马娘",)
            for source, candidate_path, kind in (
                (mecha + "。", path, "text_data_dict.json"),
                (mecha, ["66", str(key)], "text_data_dict.json"),
                (mecha, path, "localize_dict.json"),
            ):
                assert not verified_item_alias_spans(source, term, source_path=kind, json_path=candidate_path)
