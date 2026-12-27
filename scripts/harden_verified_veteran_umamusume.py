from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

SOURCE="殿堂赛马娘"
TARGET="Veteran Umamusume"
TERM="system.veteran_umamusume"
FINDING="cf-bc59a834265ac8d5"
SCOPE=dict(source_paths=["character_system_text_dict.json","hashed_dict.json","localize_dict.json","text_data_dict.json"],match_mode="contains",invalidation_scope="item")
BASIS=("Official Cygames Global news https://umamusume.com/news/1214/ (Champions Meeting), https://umamusume.com/news/1233/ (Spark Research) and https://umamusume.com/news/1241/ (Transfer Requests) explicitly use Veteran Umamusume for the trained-character system. Japanese official race event guide https://umamusume.jp/contents/game/raceevent/?t=3 denotes the same concept 殿堂入りウマ娘. All 106 pinned e7776e4 exact Chinese compound occurrences reviewed across four source paths; not a Hall of Fame award or generic Mã Nương. Preserve separate generic world aliases.")

def upsert(rows,record,key):
    r=next((r for r in rows if r.get(key)==record[key]),None)
    if r is None:rows.append(record)
    else:r.update(record)

def harden(root:Path=ROOT):
    names=("canonical_findings","term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/(n+".json") for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    row=next(r for r in data["canonical_findings"]["findings"] if r.get("finding_id")==FINDING)
    if row.get("source_zh_cn")!=SOURCE or not row.get("evidence") or not all(e.get("source_path") in SCOPE["source_paths"] and SOURCE in e.get("source_text","") for e in row["evidence"]):
        raise ValueError("unverified Veteran Umamusume evidence")
    row["suggested_targets_vi"]=list(dict.fromkeys([*(row.get("suggested_targets_vi") or []),TARGET]))
    community=data["ui_community_terms"]["terms"]
    upsert(community,dict(id=TERM,category="system",source_aliases=[SOURCE,"殿堂入りウマ娘"],preferred=TARGET,compact=[],accepted=[TARGET],forbidden=["Mã Nương Điện Danh Vọng","Mã Nương Đại sảnh Danh vọng","Mã Nương Danh vọng"],require_accepted=True,basis=BASIS,**SCOPE),"id")
    upsert(data["terminology_reviews"]["decisions"],dict(decision_id="audit.finding.veteran-umamusume",source_zh_cn=SOURCE,action="lock",target_vi=TARGET,kind="system_label",category="system",ja=["殿堂入りウマ娘"],note=BASIS,**SCOPE),"decision_id")
    for rows,term_id in ((data["term_registry"]["terms"],"world.umamusume"),(community,"common.world.umamusume")):
        term=next(r for r in rows if r.get("id")==term_id)
        term["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(term.get("exclude_alias_occurrences_within") or []),SOURCE,"殿堂入りウマ娘"]))
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_veteran_umamusume_changed="+str(harden()).lower())
