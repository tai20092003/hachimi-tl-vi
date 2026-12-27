from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ALIASES=["传奇比赛","传奇赛事"]
DAILY=["每日传奇比赛","每日传奇赛事"]
ALL_PATHS=["localize_dict.json","text_data_dict.json","hashed_dict.json","character_system_text_dict.json"]

def upsert(rows,record,key):
    r=next((r for r in rows if r.get(key)==record[key]),None)
    if r is None:rows.append(record)
    else:r.update(record)

def harden(root:Path=ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/(n+".json") for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    terms=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    # All 1,492 exact compound occurrences were enumerated by source domain:
    # 传奇赛事 appears 405 times, all in category 67 mission tasks.
    # 传奇比赛 is the same established mode in other race/mission/UI contexts.
    # Official Global https://umamusume.com/news/1230/ uses Daily Legend Races
    # for the mode and Legend Race for event/ticket compounds. JP publisher
    # https://umamusume.jp/contents/game/raceevent?t=3 confirms レジェンドレース.
    basis="Official Cygames Global https://umamusume.com/news/1230/ specifies Daily Legend Races and limited-time Legend Race events; official JP race event guide https://umamusume.jp/contents/game/raceevent?t=3 verifies same game mode. Pinned Chinese aliases 传奇比赛 and 传奇赛事 refer to this mode, not generic race. Preserve approved singular/plural forms."
    base_scope=dict(source_paths=ALL_PATHS,match_mode="contains",invalidation_scope="item")
    upsert(terms,dict(id="event.legend_races.verified",category="event",source_aliases=ALIASES,preferred="Legend Races",compact=[],accepted=["Legend Race","Legend Races"],forbidden=["Giải đấu Huyền thoại"],require_accepted=True,basis=basis,**base_scope),"id")
    upsert(terms,dict(id="event.daily_legend_races.verified",category="event",source_aliases=DAILY,preferred="Daily Legend Races",compact=[],accepted=["Daily Legend Race","Daily Legend Races"],forbidden=[],require_accepted=True,basis=basis,**base_scope),"id")
    # Keep the previously reviewed singular transfer-notice lock unchanged.
    upsert(decisions,dict(decision_id="audit.finding.legend-races-variant",source_zh_cn="传奇赛事",action="lock",target_vi="Legend Race",kind="system_label",category="event",note=basis,source_paths=["text_data_dict.json"],json_path_prefixes=[["67"]],match_mode="contains",invalidation_scope="item"),"decision_id")
    upsert(decisions,dict(decision_id="audit.finding.daily-legend-races",source_zh_cn="每日传奇比赛",zh_cn_aliases=["每日传奇赛事"],action="lock",target_vi="Daily Legend Race",kind="system_label",category="event",note=basis,**base_scope),"decision_id")
    race=next(r for r in data["term_registry"]["terms"] if r.get("id")=="race.generic")
    race["exclude_source_contains"]=[s for s in race.get("exclude_source_contains",[]) if s!="传奇比赛"]
    race["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(race.get("exclude_alias_occurrences_within") or []),*ALIASES,"レジェンドレース"]))
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_legend_races_aliases_changed="+str(harden()).lower())
