import copy
import json
from pathlib import Path
import shutil

from scripts.harden_dec28_exact_residual_scopes import harden
from scripts.resolve_context_guard_findings import resolve

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads("[{\"finding_id\":\"cf-c90fbb5e568c6224\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"131\",\"352\"],\"source_text\":\"以非第2人气以下的身份赢得皋月赏，并以第1人气的身份出战菊花赏，同时赢得日本德比、宝冢纪念（古马级）、天皇赏（秋）（古马级）、日本杯（古马级）\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"14\"],\"source_text\":\"札幌・函馆的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"15\"],\"source_text\":\"福岛・新潟・盛岡的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"16\"],\"source_text\":\"中山・船桥的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"17\"],\"source_text\":\"京都・阪神的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"18\"],\"source_text\":\"小仓的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-b9e21b82a4226ede\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"143\",\"22\"],\"source_text\":\"川崎的比赛获胜的话\\\\n能够与粉丝再会，获得力量\"},{\"finding_id\":\"cf-6ee0a4a0ab083d35\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"147\",\"2033801\"],\"source_text\":\"加速领放架势\"},{\"finding_id\":\"cf-6ee0a4a0ab083d35\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"147\",\"2033802\"],\"source_text\":\"加速领放架势\"},{\"finding_id\":\"cf-6ee0a4a0ab083d35\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"147\",\"2033803\"],\"source_text\":\"加速领放架势\"},{\"finding_id\":\"cf-0d086fecdb53c3ca\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"150\",\"30286\"],\"source_text\":\"吉兆招福巧克力来福\"},{\"finding_id\":\"cf-f41a24989f2365bf\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"171\",\"1513\"],\"source_text\":\"目标比赛回合干劲上佳时与马娘对话\"},{\"finding_id\":\"cf-cc6545ba285169a4\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"171\",\"1514\"],\"source_text\":\"目标比赛回合干劲不佳时与马娘对话\"},{\"finding_id\":\"cf-89e6aa7d2ef841e1\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"171\",\"1515\"],\"source_text\":\"目标比赛回合干劲极差时与马娘对话\"},{\"finding_id\":\"cf-f41a24989f2365bf\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"171\",\"1516\"],\"source_text\":\"干劲上佳时与马娘对话\"},{\"finding_id\":\"cf-021b935888ad729a\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"171\",\"1518\"],\"source_text\":\"干劲稍差时与马娘对话\"},{\"finding_id\":\"cf-4b280807840bff2b\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"172\",\"10030301\"],\"source_text\":\"速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子\"},{\"finding_id\":\"cf-4b280807840bff2b\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"172\",\"10030302\"],\"source_text\":\"速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子\"},{\"finding_id\":\"cf-4b280807840bff2b\",\"source_path\":\"text_data_dict.json\",\"json_path\":[\"172\",\"10030303\"],\"source_text\":\"速度上限、耐力上限和智力上限提升 ,\\\\n能获得「载歌载舞 喜乐无边」技能折扣的因子\"}]")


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
    assert len(ledger["findings"]) == 9
    assert resolve(tmp_path, ledger=ledger)
    assert all(finding["canonical_resolution"] for finding in ledger["findings"])
    assert not resolve(tmp_path, ledger=ledger)

    for finding in ledger["findings"]:
        for key, value in (("source_path", "other.json"), ("json_path", ["0", "0"]), ("source_text", "invalid")):
            broken = copy.deepcopy(finding)
            broken["evidence"].append(dict(broken["evidence"][0], **{key: value}))
            assert resolve(tmp_path, ledger={"findings": [broken]})
            assert broken["canonical_resolution"] is None
