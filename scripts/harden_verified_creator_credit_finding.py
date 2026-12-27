"""Keep verified creator-credit names Romanized within music metadata only."""
from __future__ import annotations

from pathlib import Path
import json
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
# Label-provided textual metadata and artists' own profiles, not audio or lyrics.
CREATORS = [
    [
        "遠藤フビト",
        "Fubito Endo",
        "https://www.youtube.com/watch?v=rHDgjiFEkKM",
        "WINNING LIVE 07 / Egao no Takaramono, lyricist"
    ],
    [
        "三好啓太",
        "Keita Miyoshi",
        "https://www.youtube.com/watch?v=rHDgjiFEkKM",
        "WINNING LIVE 07 / Egao no Takaramono, composer"
    ],
    [
        "本多友紀",
        "Yuki Honda",
        "https://www.youtube.com/watch?v=l4twV79zP5s",
        "Umayuru album / Eien no Shikisai, composer; cross-check Japanese task and source"
    ],
    [
        "俊龍",
        "Shunryu",
        "https://www.youtube.com/watch?v=sNAE1u-Zyl4",
        "ANIMATION DERBY 05 remaster, composer/lyricist"
    ],
    [
        "中村彼方",
        "Kanata Nakamura",
        "https://kanatanakamura.com/",
        "Author's official website; also label unbreakable metadata https://www.youtube.com/watch?v=POY0sE74Jek"
    ],
    [
        "田村ジュン",
        "Jun Tamura",
        "https://www.youtube.com/watch?v=POY0sE74Jek",
        "unbreakable remaster, composer/arranger"
    ],
    [
        "淺田美咲",
        "Misaki Asada",
        "https://www.youtube.com/watch?v=iRy-MGdFtH8",
        "WINNING LIVE 06 / Golshin Golshin Golshinshin, songwriter"
    ],
    [
        "堀江晶太",
        "Shota Horie",
        "https://www.penguinresearch.jp/bio/",
        "Artist's own band profile, Romanized self-credit"
    ],
    [
        "水野谷怜",
        "Ren Mizunoya",
        "https://www.youtube.com/watch?v=dZ7ph438jZI",
        "WINNING LIVE 08 / LIKE THE WIND, composer/arranger"
    ],
    [
        "原田篤",
        "Atsushi Harada",
        "https://www.youtube.com/watch?v=xVHBTM754Iw",
        "ANIMATION DERBY Season 2 vol.3 / Negai no Katachi, composer/lyricist"
    ],
    [
        "脇眞富",
        "Masatomi Waki",
        "https://www.youtube.com/watch?v=xVHBTM754Iw",
        "ANIMATION DERBY Season 2 vol.3 / Negai no Katachi, arranger"
    ],
    [
        "伊藤和馬",
        "Kazuma Ito",
        "https://www.youtube.com/watch?v=wq0S1dbTWio",
        "WINNING LIVE 11 / Everlasting BEATS, composer/arranger"
    ],
    [
        "椎名宇伊",
        "Ui Shiina",
        "https://www.youtube.com/watch?v=EcQiB16lp6I",
        "WINNING LIVE 07 / Mejiro Sanka, lyricist"
    ],
    [
        "久保早瑠菜",
        "Haruna Kubo",
        "https://www.youtube.com/watch?v=EcQiB16lp6I",
        "WINNING LIVE 07 / Mejiro Sanka, composer/arranger"
    ],
    [
        "内田哲也",
        "Tetsuya Uchida",
        "https://www.youtube.com/watch?v=ysr6DfdDfds",
        "WINNING LIVE 11 / DRAMATIC JOURNEY, composer"
    ],
    [
        "大熊淳生",
        "Atsuki Okuma",
        "https://www.youtube.com/watch?v=ysr6DfdDfds",
        "WINNING LIVE 11 / DRAMATIC JOURNEY, composer/arranger"
    ],
    [
        "滝澤俊輔",
        "Shunsuke Takizawa",
        "https://www.youtube.com/watch?v=ysr6DfdDfds",
        "WINNING LIVE 11 / DRAMATIC JOURNEY, composer/arranger"
    ]
]


def rules():
    for source, target, url, identity in CREATORS:
        slug = target.lower().replace(" ", "_")
        scope = {
            "source_paths": ["text_data_dict.json"],
            "json_path_prefixes": [["17"]],
            "match_mode": "contains",
            "invalidation_scope": "item",
        }
        basis = f"Verified creator identity: {identity}; official evidence {url}"
        yield (
            {
                "id": f"proper_name.{slug}.credit17",
                "category": "proper_name",
                "source_aliases": [source],
                "preferred": target,
                "accepted": [target],
                "compact": [],
                "forbidden": [source],
                "require_accepted": True,
                "basis": basis,
                **scope,
            },
            {
                "decision_id": f"audit.finding.creator-{slug}-credit17",
                "source_zh_cn": source,
                "target_vi": target,
                "action": "lock",
                "kind": "proper_name",
                "category": "proper_name",
                "note": basis,
                **scope,
            },
        )


def _upsert(path: Path, key: str, identifier: str, records: list[dict[str, Any]]) -> bool:
    payload = json.loads(path.read_text(encoding="utf-8"))
    before = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    rows = payload.setdefault(key, [])
    slots = {row.get(identifier): index for index, row in enumerate(rows) if isinstance(row, dict)}
    for record in records:
        if record[identifier] not in slots:
            rows.append(record)
        else:
            rows[slots[record[identifier]]].update(record)
    if before == json.dumps(payload, ensure_ascii=False, sort_keys=True):
        return False
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return True


def harden(repo_root: Path = ROOT) -> bool:
    pairs = list(rules())
    community = _upsert(repo_root / "glossary/ui_community_terms.json", "terms", "id", [term for term, _ in pairs])
    reviewed = _upsert(repo_root / "glossary/terminology_reviews.json", "decisions", "decision_id", [decision for _, decision in pairs])
    return community or reviewed


if __name__ == "__main__":
    print(f"verified_creator_credits_changed={str(harden()).lower()}")
