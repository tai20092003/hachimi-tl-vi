from __future__ import annotations

"""JP-backed named Skill identity for the exact pinned standalone titles.

The original curation defers and bridge-risk evidence are preserved.  The
generated risk registry may retire only these identities after the ordinary
terminology compiler has produced real scoped locks.  No source or translation
result is rewritten by this hardener.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads(r'''[
  {
    "id": "203741",
    "source": "一念胜负",
    "jp": "刹那の勝機",
    "draft": "Cơ Hội Thắng Trong Chớp Mắt",
    "game": "https://umamusu.wiki/Game:Skills/203741",
    "primary": []
  },
  {
    "id": "105102211",
    "source": "一抹春风荡头纱",
    "jp": "ヴェール揺らす春疾風",
    "draft": "Gió Xuân Thổi Tung Voan Cưới",
    "game": "https://umamusu.wiki/Game:Skills/105102211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "106103221",
    "source": "一流的存在",
    "jp": "一流の在り方",
    "draft": "Phong Thái Hạng Nhất",
    "game": "https://umamusu.wiki/Game:Skills/106103221",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "107001211",
    "source": "一等星的华丽曲",
    "jp": "一等星のアラベスク",
    "draft": "Arabesque Của Sao Sáng Nhất",
    "game": "https://umamusu.wiki/Game:Skills/107001211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "110402111",
    "source": "伏龙觉醒",
    "jp": "伏竜は目覚めて",
    "draft": "Phục Long Thức Tỉnh",
    "game": "https://umamusu.wiki/Game:Skills/110402111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "105701211",
    "source": "大地奏鸣",
    "jp": "弾む大地",
    "draft": "Mặt Đất Rộn Ràng",
    "game": "https://umamusu.wiki/Game:Skills/105701211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "110702211",
    "source": "大航海任我逍遥",
    "jp": "大航海、飄々と",
    "draft": "Đại Hải Trình, Tiêu Dao",
    "game": "https://umamusu.wiki/Game:Skills/110702211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "107001111",
    "source": "岿然之星",
    "jp": "揺るがぬアスター",
    "draft": "Aster Vững Vàng",
    "game": "https://umamusu.wiki/Game:Skills/107001111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "101202211",
    "source": "斗魂切蛋糕！",
    "jp": "闘魂入刀！",
    "draft": "Cắt Bánh Đầy Khí Thế!",
    "game": "https://umamusu.wiki/Game:Skills/101202211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "103902121",
    "source": "最强最劲公主",
    "jp": "最っっっ高のプリンセス",
    "draft": "Công Chúa Đỉnh Của Đỉnh",
    "game": "https://umamusu.wiki/Game:Skills/103902121",
    "primary": []
  },
  {
    "id": "210342",
    "source": "梦想的再生",
    "jp": "夢の再生方法",
    "draft": "Cách Tái Sinh Giấc Mơ",
    "game": "https://umamusu.wiki/Game:Skills/210342",
    "primary": []
  },
  {
    "id": "100471",
    "source": "此身为剑所天成、拔剑！",
    "jp": "掲げよ、己が魂の剣を！",
    "draft": "Giương Cao Thanh Kiếm Linh Hồn!",
    "game": "https://umamusu.wiki/Game:Skills/100471",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "106502211",
    "source": "英里神 降☆临",
    "jp": "マイル神、爆☆誕",
    "draft": "Thần Mile Giáng☆Thế",
    "game": "https://umamusu.wiki/Game:Skills/106502211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "104701111",
    "source": "英雄之路的指明灯",
    "jp": "英雄への道標",
    "draft": "Chỉ Lối Thành Anh Hùng",
    "game": "https://umamusu.wiki/Game:Skills/104701111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "102202211",
    "source": "茉莉安的矛戟",
    "jp": "モリガンの矛戟",
    "draft": "Mâu Kích Của Morrígan",
    "game": "https://umamusu.wiki/Game:Skills/102202211",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "111002111",
    "source": "荣华之路、谁人能挡",
    "jp": "栄華の歩み、誰ぞ遮る",
    "draft": "Bước Đường Vinh Hoa, Ai Dám Cản",
    "game": "https://umamusu.wiki/Game:Skills/111002111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "109901211",
    "source": "观光大使名声大噪",
    "jp": "観光大使の面目躍如！",
    "draft": "Xứng Danh Đại Sứ Du Lịch!",
    "game": "https://umamusu.wiki/Game:Skills/109901211",
    "primary": []
  },
  {
    "id": "100202121",
    "source": "跨越沧海的遁走曲",
    "jp": "滄海を越えしフーガ",
    "draft": "Khúc Fugue Vượt Trùng Dương",
    "game": "https://umamusu.wiki/Game:Skills/100202121",
    "primary": [
      "https://umamusume.jp/news/detail?id=155",
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "102901221",
    "source": "决心的毅力女孩",
    "jp": "決意の根性娘",
    "draft": "Cô Gái Quyết Chí",
    "game": "https://umamusu.wiki/Game:Skills/102901221",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "100302111",
    "source": "赛事的天才",
    "jp": "レースの天才",
    "draft": "Thiên Tài Đường Đua",
    "game": "https://umamusu.wiki/Game:Skills/100302111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "100402111",
    "source": "心动☆悍马娘！",
    "jp": "ドキッ☆じゃじゃウマ娘！",
    "draft": "Thót Tim☆Mã Nương Bất Kham!",
    "game": "https://umamusu.wiki/Game:Skills/100402111",
    "primary": []
  },
  {
    "id": "101402121",
    "source": "神鹰腾跃术",
    "jp": "コンドル跳躍術",
    "draft": "Kỹ Thuật Bật Nhảy Của Condor",
    "game": "https://umamusu.wiki/Game:Skills/101402121",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  },
  {
    "id": "101402211",
    "source": "腾飞的神鹰",
    "jp": "昇りコンドル",
    "draft": "Condor Vút Lên",
    "game": "https://umamusu.wiki/Game:Skills/101402211",
    "primary": []
  },
  {
    "id": "102202111",
    "source": "将回忆变作力量",
    "jp": "思い出を力に変えて",
    "draft": "Biến Ký Ức Thành Sức Mạnh",
    "game": "https://umamusu.wiki/Game:Skills/102202111",
    "primary": [
      "https://umamusume.jp/news/detail?id=3413"
    ]
  }
]''')
RISK_IDS = {row["id"] for row in ROWS[:18]}
FAMILIES = {
    "100471": {
        "aliases": ["此身为剑所天成,拔剑！", "此身为剑所天成 拔剑！"],
        "paths": [["47", "900471"]] + [[c, f"1047010{i}"] for c in ("147", "172") for i in range(1, 4)],
    },
    "210342": {
        "aliases": [],
        "paths": [[c, f"210340{i}"] for c in ("147", "172") for i in range(1, 4)],
    },
}
TERM_MASKS = {
    "race.generic": ["赛事的天才"],
    "reviewed.skill_name.3346bd209f49": ["心动☆悍马娘！"],
    "reviewed.skill_name.e03cd93256b6": ["心动☆悍马娘！"],
    "character.el_condor_pasa": ["神鹰腾跃术", "腾飞的神鹰"],
    "stat.power": ["将回忆变作力量"],
    "stat.guts": ["决心的毅力女孩"],
}
COMMUNITY_MASKS = {
    "common.stat.power": ["将回忆变作力量"],
    "common.stat.guts": ["决心的毅力女孩"],
}
STAT_DECISIONS = {
    "stat.power": "parallel.ctx-67f8551f77807292-v1.term-0238.11",
    "stat.guts": "parallel.ctx-67f8551f77807292-v1.term-0239.15",
}


def _upsert(rows, row, key):
    prior = next((value for value in rows if value.get(key) == row[key]), None)
    if prior is None:
        rows.append(row)
    else:
        prior.update(row)


def _mask(row, values):
    row["exclude_alias_occurrences_within"] = list(
        dict.fromkeys([*(row.get("exclude_alias_occurrences_within") or []), *values])
    )


def harden(root: Path = ROOT) -> bool:
    names = ("term_registry", "ui_community_terms", "terminology_reviews", "characters")
    paths = {name: root / "glossary" / f"{name}.json" for name in names}
    data = {name: json.loads(path.read_bytes()) for name, path in paths.items()}
    before = json.dumps(data, ensure_ascii=False, sort_keys=True)
    registry = data["term_registry"]["terms"]
    community = data["ui_community_terms"]["terms"]
    decisions = data["terminology_reviews"]["decisions"]
    for ident, values in TERM_MASKS.items():
        term = next(row for row in registry if row.get("id") == ident)
        _mask(term, values)
        decision_id = term.get("review", {}).get("decision_id") or STAT_DECISIONS.get(ident)
        if decision_id:
            decision = next(row for row in decisions if row.get("decision_id") == decision_id)
            decision["exclude_alias_occurrences_within"] = list(term["exclude_alias_occurrences_within"])
    for ident, values in COMMUNITY_MASKS.items():
        _mask(next(row for row in community if row.get("id") == ident), values)
    _mask(data["characters"]["characters"]["1014"], TERM_MASKS["character.el_condor_pasa"])

    for row in ROWS:
        ident, source, jp, target = (row[key] for key in ("id", "source", "jp", "draft"))
        if ident in RISK_IDS or ident == "102901221":
            if not any(d.get("source_zh_cn") == source and d.get("action") == "defer" for d in decisions):
                raise ValueError(f"Missing historical curation defer for {ident}")
        family = FAMILIES.get(ident, {})
        keys = [["47", ident], *family.get("paths", [])]
        aliases = [source, *family.get("aliases", [])]
        scope = dict(source_paths=["text_data_dict.json"], json_path_prefixes=keys,
                     match_mode="contains" if family else "exact", invalidation_scope="item")
        evidence = (
            f"Exact pinned e7776e4 title/Skill ID {ident}: JP {jp}, confirmed by {row['game']}. "
            + (f"Publisher confirms the exact JP name: {', '.join(row['primary'])}. " if row["primary"] else
               "Exact numeric game-data identity and independent existing source bridge/JP evidence, not a publisher English label. ")
            + "Source inventory verified all associated title/factor keys; preserve original JP meaning and commercial-game title style. "
              "Any prior defer remains historical evidence; this specific scoped lock supersedes it."
        )
        _upsert(community, dict(id=f"skill.verified_jp.{ident}", category="skill_name",
                   source_aliases=aliases, preferred=target, compact=[], accepted=[target], forbidden=[],
                   require_accepted=True, basis=evidence, **scope), "id")
        _upsert(decisions, dict(decision_id=f"audit.finding.verified-jp-skill-{ident}",
                   source_zh_cn=source, zh_cn_aliases=aliases[1:], ja=[jp], action="lock",
                   target_vi=target, kind="skill_name", category="skill_name", note=evidence, **scope), "decision_id")
    if before == json.dumps(data, ensure_ascii=False, sort_keys=True):
        return False
    for name, path in paths.items():
        path.write_text(json.dumps(data[name], ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
    return True


if __name__ == "__main__":
    print("verified_jp_skill_identity_changed=" + str(harden()).lower())
