"""Exact Veteran tutorial variant and publisher-confirmed comic title metadata."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VETERAN_SOURCE="殿堂级赛马娘"
VETERAN_TARGET="Veteran Umamusume"
VETERAN_KEYS=[["63","357"],["63","359"]]
MANGA_SOURCE="STARTING GATE! ―ウマ娘プリティ\\nーダービー―"
MANGA_TARGET="STARTING GATE! ―Umamusume: Pretty\\nDerby―"
MANGA_KEYS=[["64","10010"],["64","10013"]]


def harden(root:Path=ROOT):
    names=("ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    terms=data["ui_community_terms"]["terms"]; decisions=data["terminology_reviews"]["decisions"]
    prior=next(r for r in terms if r.get("id")=="system.veteran_umamusume")
    assert prior["preferred"]==VETERAN_TARGET
    def upsert(records,row,key):
        old=next((r for r in records if r.get(key)==row[key]),None)
        if old is None:records.append(row)
        else:old.update(row)
    for ident,source,target,jp,kind,keys,basis in (
        ("system.veteran_umamusume.tutorial_variant",VETERAN_SOURCE,VETERAN_TARGET,"殿堂入りウマ娘","system_label",VETERAN_KEYS,
         "Official Cygames Global https://umamusume.com/news/1214/, https://umamusume.com/news/1233/ and official Japanese race-event guide https://umamusume.jp/contents/game/raceevent/?t=3 confirm trained Veteran Umamusume. Pinned e7776e4 contains exactly two alternate wording 殿堂级赛马娘, both Practice tutorial records. In 63/357 the separate generic Mã Nương mentions remain strict."),
        ("product.starting_gate_manga_title",MANGA_SOURCE,MANGA_TARGET,"STARTING GATE! ―ウマ娘プリティーダービー―","product_title",MANGA_KEYS,
         "Cygames Cycomi official manga series https://cycomi.com/title/51, publisher volume 5 https://e-comi.shogakukan.co.jp/books/09D087010004d0000000 and volume 6 https://e-comi.shogakukan.co.jp/books/09D087010005d0000000. Exact pinned purchase-bonus text for these two manga volumes; preserve STARTING GATE! and established official game brand Umamusume: Pretty Derby, with corresponding display line break. This is book title metadata, not a song or recording."),
    ):
        scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,match_mode="contains",invalidation_scope="item")
        upsert(terms,dict(id=ident,category=kind,source_aliases=[source],preferred=target,
                          compact=[],accepted=[target],forbidden=[],require_accepted=True,basis=basis,**scope),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.{ident}",source_zh_cn=source,
                              ja=[jp],action="lock",target_vi=target,kind=kind,category=kind,note=basis,**scope),"decision_id")
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_tutorial_veteran_manga_changed="+str(harden()).lower())
