"""Exact 10 pinned Skill descriptions with JP-proven race mechanics."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FURLONG=(
    ("2",("203061",)),
    ("3",("203071",)),
    ("4",("101201","901201")),
)
DUELING=("107901211","203151","203152","203471","203472","210121")


def harden(root:Path=ROOT):
    names=("ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    community=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    def upsert(items,row,key):
        old=next((r for r in items if r.get(key)==row[key]),None)
        if old is None:items.append(row)
        else:old.update(row)
    entries=[]
    for n,ids in FURLONG:
        sources=" ".join(f"https://umamusu.wiki/Game:Skills/{i}" for i in ids)
        basis=(f"Exact JP Skill description {n}ハロン目 at pinned text_data category48 IDs {', '.join(ids)}: {sources}. "
               "JRA official glossary https://www.jra.go.jp/kouza/yougo/w10.html defines ハロン (furlong) as Japan's 200m convention. "
               "Chinese 第n浪 is the game distance segment, not a wave, bend or generic race phase. Preserve the exact ordinal; do not insert additional metric quantities.")
        entries.append((f"race.mechanic.furlong.{n}",f"第{n}浪",f"furlong thứ {n}",f"{n}ハロン目",ids,"mechanic",basis))
    sources=" ".join(f"https://umamusu.wiki/Game:Skills/{i}" for i in DUELING[:-1])
    basis=("Exact JP Skill description 追い比べ for six pinned category48 keys. " +sources+
           " https://xn--gck1f423k.xn--1bvt37a.tools/skills/210121 confirms JP 追い比べ and actual activation condition of 210121, whose Global description uses dueling https://umamusu.wiki/Game:Skills/210121. "
           "Cygames https://umamusume.jp/steam-news/detail?id=3558 confirms 追い比べ is a distinct race mechanic. "
           "The exact source alias 冲刺比拼 refers to Dueling here, not generic competition or sprinting; retain explicit running-style restrictions and numeric values.")
    entries.append(("race.mechanic.dueling","冲刺比拼","Dueling","追い比べ",DUELING,"race_state",basis))
    for ident,source,target,jp,ids,category,basis in entries:
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["48",i] for i in ids],match_mode="contains",invalidation_scope="item")
        upsert(community,dict(id=ident,category=category,source_aliases=[source],preferred=target,compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.{ident}",source_zh_cn=source,ja=[jp],action="lock",target_vi=target,kind="system_label",category=category,note=basis,**scope),"decision_id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_race_mechanics_changed="+str(harden()).lower())
