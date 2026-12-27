"""Pinned trainer achievement, exchange and maiden-race terminology scope."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACKS = (
    ("札幌", "札幌", "Sapporo"), ("函馆", "函館", "Hakodate"),
    ("新潟", "新潟", "Niigata"), ("福岛", "福島", "Fukushima"),
    ("中山", "中山", "Nakayama"), ("东京", "東京", "Tokyo"),
    ("中京", "中京", "Chukyo"), ("京都", "京都", "Kyoto"),
    ("阪神", "阪神", "Hanshin"), ("小仓", "小倉", "Kokura"),
    ("大井", "大井", "Oi"), ("川崎", "川崎", "Kawasaki"),
    ("船桥", "船橋", "Funabashi"), ("盛岡", "盛岡", "Morioka"),
)
MAIDEN_BASIS = (
    "JRA official glossary https://www.jra.go.jp/keiba/overseas/yougo/m_list.html "
    "maps maiden to 未勝利, with condition explained at https://www.jra.go.jp/kouza/yougo/w63.html. "
    "Existing locked race.ui.maiden = Maiden Race. Pinned source e7776e4: 399 stage-qualified "
    "race table labels in categories 28/29/32, 59 bare category33 labels, four exact localize "
    "requirements and four equivalent tutorial rows. The prior 20 materialized stage labels "
    "already use Junior Maiden or Classic Maiden. Use established game/race labels rather "
    "than the literal calque 'Chưa đăng quang'; preserve other negation and numbers."
)
TRACK_BASIS = (
    "Exact trainer title Japanese リーディング, condition 200 wins at each racecourse. "
    "Pinned category65/100501..100514, numeric/source mapping "
    "https://wiki.biligame.com/umamusume/中日文对比表 and title/condition "
    "https://wiki.biligame.com/umamusume/称号, corroborated by "
    "https://gamewith.jp/uma-musume/article/show/290132. This is a racecourse "
    "champion achievement, not the Front Runner running strategy. Other strategy titles "
    "and skill names are not covered."
)


def harden(root: Path = ROOT) -> bool:
    names = ("ui_community_terms", "terminology_reviews")
    paths = {n: root / "glossary" / f"{n}.json" for n in names}
    data = {n: json.loads(p.read_bytes()) for n, p in paths.items()}
    before = json.dumps(data, ensure_ascii=False, sort_keys=True)
    terms = data["ui_community_terms"]["terms"]
    decisions = data["terminology_reviews"]["decisions"]

    def upsert(items, row, key):
        old = next((r for r in items if r.get(key) == row[key]), None)
        if old is None:
            items.append(row)
        else:
            old.update(row)

    def add(ident, aliases, target, jp, category, file, keys, mode, basis):
        scope = dict(source_paths=[file], json_path_prefixes=keys,
                     match_mode=mode, invalidation_scope="item")
        upsert(terms, dict(id=ident, category=category, source_aliases=aliases,
                           preferred=target, compact=[], accepted=[target],
                           forbidden=[], require_accepted=True, basis=basis, **scope), "id")
        row = dict(decision_id=f"audit.finding.{ident}", source_zh_cn=aliases[0],
                   ja=[jp], action="lock", target_vi=target, kind=category,
                   category=category, note=basis, **scope)
        if len(aliases) > 1:
            row["zh_cn_aliases"] = aliases[1:]
        upsert(decisions, row, "decision_id")

    add("system.trainee_exchange_points.gift_variant", ["赛马娘兑换点数"],
        "Exchange Points của Trainee", "育成ウマ娘交換Pt", "system_label",
        "text_data_dict.json", [["64","19"],["64","20"]], "contains",
        "Cygames official https://umamusume.jp/news/detail?id=3567 confirms expiration "
        "auto-converts 育成ウマ娘交換Pt. Pinned Gacha0001/0022/0030/0048/0050/0051/"
        "0057/0059/0060/Shop0075 use the same approved Trainee Exchange Points concept. "
        "Only two shortened gift-source wording variants; do not change generic Mã Nương.")
    for i, (zh, jp, track) in enumerate(TRACKS, 100501):
        add(f"achievement.leading.{i}", [zh + "领跑者"], "Bá Chủ " + track,
            jp + "リーディング", "achievement_title", "text_data_dict.json",
            [["65", str(i)]], "exact", TRACK_BASIS)

    add("song.hajimari_no_signal.achievement",
        ["比赛开始的信号", "はじまりのSignal"], "Hajimari no Signal",
        "はじまりのSignal", "song_title", "text_data_dict.json",
        [["16","1025"],["65","100608"],["66","100608"],["67","600608"]],
        "contains", "Publisher title metadata https://umamusume.lantis.jp/discography/winning-live-01/. "
        "Existing approved title 16/1025 Hajimari no Signal and three linked achievement/"
        "watch-song keys. These are title references only; do not modify race-signal prose.")
    add("song.tucker_grindin_island.metadata", ["塔可的技能提升岛"],
        "Tucker's Grindin' Island", "タッカー's スキルアップアイランド", "song_title",
        "text_data_dict.json", [["16","1154"],["65","100644"],["66","100644"],["67","600644"]],
        "contains", "Publisher title metadata https://umamusume.lantis.jp/discography/winning-live-28/ "
        "and Cygames https://umamusume.jp/news/detail?id=2629; English distributor title "
        "https://music.apple.com/us/song/1817381390. Four exact pinned title references; "
        "no lyrics or recordings used. Generic Skill and increase mechanics remain strict.")

    for ident, alias, target, jp in (
        ("junior", "新马级未冠赛", "Junior Maiden", "ジュニア級未勝利"),
        ("classic", "经典级未冠赛", "Classic Maiden", "クラシック級未勝利"),
    ):
        add(f"race.ui.maiden.{ident}", [alias], target, jp, "race_ui",
            "text_data_dict.json", [["28"],["29"],["32"]], "exact", MAIDEN_BASIS)
    for suffix, file, keys in (
        ("localize_exact", "localize_dict.json",
         [[k] for k in ("SingleMode0484","SingleMode0489","SingleMode0492","TrainingChallenge4180923")]),
        ("tutorial_text", "text_data_dict.json", [["63","48"]]),
        ("tutorial_hashed", "hashed_dict.json",
         [[k] for k in ("3202078309135828321","4533368223248288721","5931279737956482497")]),
    ):
        add("race.ui.maiden." + suffix, ["未冠赛"], "Maiden Race", "未勝利戦",
            "race_ui", file, keys, "contains", MAIDEN_BASIS)

    if before == json.dumps(data, ensure_ascii=False, sort_keys=True):
        return False
    for n, p in paths.items():
        p.write_text(json.dumps(data[n], ensure_ascii=False, indent=2) + "\n",
                     encoding="utf8", newline="\n")
    return True


if __name__ == "__main__":
    print("verified_achievement_exchange_maiden_changed=" + str(harden()).lower())
