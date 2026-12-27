"""Verified local cases of nested aliases and distinct name/skill contexts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Concrete pinned source evidence, not a new blanket exemption for stat terms:
# 1502/27+53, 1510/72, exact 147 skill title + 310 label, spoken 1518/74.
POWER_PHRASES=[
    "把憧憬变成力量",
    "那天的约定给我带来了力量",
    "知识就是力量",
    "用这份力量，抓住胜利。",
    "精神力量",
]
WORLD_PHRASES=["赛马娘锦标","赛马娘，Pretty Derby"]
# Verified game-specific race identities, not their real-world JRA counterparts.
# Hanshin's pinned mission records include exact JP 阪神ウマ娘ステークス.
GAME_STAKES={
    "race.kyoto_himba_stakes": ("京都赛马娘锦标","京都ウマ娘ステークス","Kyoto Uma Musume Stakes",["28","29","32","33","36","38","111"]),
    "race.hanshin_himba_stakes": ("阪神赛马娘锦标","阪神ウマ娘ステークス","Hanshin Uma Musume Stakes",["28","29","32","33","36","38","67","111","8600509123726769320"]),
}
STAKE_BASIS="Verified game-specific title, not the historical JRA Himba race name. Pinned queue e7776e4 (Hanshin category67 explicitly gives 阪神ウマ娘ステークス), and JP/Global game race data https://gametora.com/umamusume/races distinguish the in-game names. Preserve the existing project convention Uma Musume Stakes."
REGISTRY_MASKS={
    "stat.power": POWER_PHRASES,
    "reviewed.skill_name.824cb2459615": ["精神力量"],
    "world.umamusume": WORLD_PHRASES,
    "reviewed.skill_name.40cce25e1bad": ["从追踪者：三，开始交流"],
    "reviewed.skill_name.5553bd077c0f": ["心灵的营养补给"],
}
COMMUNITY_MASKS={
    "common.stat.power": POWER_PHRASES,
    "common.world.umamusume": WORLD_PHRASES,
}
SUPPORT_ID="reviewed.support_unique_effect_name.8976e3f9943d"
SUPPORT_SOURCE="这就是我的赛马娘偶像道☆"
SUPPORT_OLD="Đây chính là con đường idol Uma Musume của tôi☆"
SUPPORT_TARGET="Đây chính là con đường thần tượng Mã Nương của tôi☆"
LIGHT_SCOPE={
    "source_paths":["text_data_dict.json"],
    "json_path_prefixes":[["120","14"],["68","227"],["68","9311"],["88","30305"]],
    "match_mode":"contains",
    "invalidation_scope":"item",
}
LIGHT_BASIS=(
    "Four exact recovered queue occurrences of 光辉致意 match Light Hello. "
    "Official Tracen-ken scenario https://umamusume.jp/contents/game/scenario/toresenken/ "
    "names 駿川たづな and ライトハロー; official character https://umamusume.jp/character/lighthello/ "
    "establishes Latin identity Light Hello. Existing 轻柔致意 identifies the same character; "
    "this alias is scoped to the four verified records only."
)


def _extend(row, key, values):
    row[key]=list(dict.fromkeys([*row.get(key,[]),*values]))


def harden(root: Path=ROOT)->bool:
    g=root/"glossary"
    changed=False
    for name,key in (("term_registry.json","terms"),("ui_community_terms.json","terms"),("terminology_reviews.json","decisions")):
        path=g/name
        payload=json.loads(path.read_bytes())
        before=json.dumps(payload,ensure_ascii=False,sort_keys=True)
        rows=payload[key]
        if name!="terminology_reviews.json":
            masks=REGISTRY_MASKS if name=="term_registry.json" else COMMUNITY_MASKS
            for row in rows:
                id=row.get("id")
                if id in {"reviewed.race_name.8fe7237e34e5","race.uma_musume_stakes.component131"}:
                    # Undo only the draft's premature exception for these names:
                    # both full game titles now correctly include the component.
                    remaining=[x for x in row.get("exclude_alias_occurrences_within",[]) if x not in ("京都赛马娘锦标","阪神赛马娘锦标")]
                    if remaining:
                        row["exclude_alias_occurrences_within"]=remaining
                    else:
                        row.pop("exclude_alias_occurrences_within",None)
                if id in GAME_STAKES and name=="term_registry.json":
                    source,ja,target,paths=GAME_STAKES[id]
                    row.update(zh_cn=[source],ja=[ja],target_vi=target,source_paths=["text_data_dict.json"]+(["hashed_dict.json"] if id.startswith("race.hanshin") else []),json_path_prefixes=[[v] for v in paths],match_mode="contains",invalidation_scope="item",note=STAKE_BASIS)
                if id in masks:
                    _extend(row,"exclude_alias_occurrences_within",masks[id])
                if id in {"stat.power","common.stat.power"}:
                    # Verified complete event title cat181/501014518, not a stat cell.
                    _extend(row,"exclude_source_exact",["力量的泉源"])
                if id=="race.generic":
                    # 唯一 exact source 目标比赛 is localize SingleMode585006. Longer
                    # objective/race prose (64 other occurrences) remains under generic lock.
                    _extend(row,"exclude_source_exact",["目标比赛"])
                if id==SUPPORT_ID and row.get("zh_cn")==[SUPPORT_SOURCE] and row.get("target_vi") in (SUPPORT_OLD,SUPPORT_TARGET):
                    row["target_vi"]=SUPPORT_TARGET
                    row["note"]="Preserve the exact stylized title while aligning ordinary species and idol wording to the reviewed Mã Nương/thần tượng Mã Nương policy."
            if name=="ui_community_terms.json":
                light={
                    "id":"proper_name.light_hello.verified_variant", "category":"proper_name",
                    "source_aliases":["光辉致意"], "preferred":"Light Hello", "compact":[],
                    "accepted":["Light Hello"], "forbidden":[], "require_accepted":True,
                    "basis":LIGHT_BASIS, **LIGHT_SCOPE,
                }
                previous=next((r for r in rows if r.get("id")==light["id"]),None)
                if previous is None:
                    rows.append(light)
                else:
                    previous.update(light)
        else:
            # Existing reviewed records keep precisely the same source scope; the
            # alias mask applies only inside the independently confirmed full phrase.
            for row in rows:
                rid=row.get("decision_id")
                if rid=="parallel.ctx-67f8551f77807292-v1.term-0071.16":
                    _extend(row,"exclude_alias_occurrences_within",["精神力量"])
                elif rid=="parallel.ctx-67f8551f77807292-v1.term-0086.06":
                    _extend(row,"exclude_alias_occurrences_within",["从追踪者：三，开始交流"])
                elif rid=="parallel.ctx-67f8551f77807292-v1.term-0077.18":
                    _extend(row,"exclude_alias_occurrences_within",["心灵的营养补给"])
                elif rid=="parallel.ctx-67f8551f77807292-v1.term-0149.16" and row.get("source_zh_cn")==SUPPORT_SOURCE and row.get("target_vi") in (SUPPORT_OLD,SUPPORT_TARGET):
                    row["target_vi"]=SUPPORT_TARGET
                    row["note"]="Preserve the exact stylized title while aligning ordinary species and idol wording to the reviewed Mã Nương/thần tượng Mã Nương policy."
            for id,(source,ja,target,paths) in GAME_STAKES.items():
                decision={
                    "decision_id":"audit.finding."+id+".game-identity",
                    "term_id":id,"source_zh_cn":source,"target_vi":target,"ja":[ja],
                    "action":"lock","kind":"race_name","category":"race_name",
                    "source_paths":["text_data_dict.json"]+(["hashed_dict.json"] if id.startswith("race.hanshin") else []),
                    "json_path_prefixes":[[v] for v in paths],"match_mode":"contains",
                    "invalidation_scope":"item","note":STAKE_BASIS,
                }
                prior=next((r for r in rows if r.get("decision_id")==decision["decision_id"]),None)
                if prior is None:
                    rows.append(decision)
                else:
                    prior.update(decision)
            light={
                "decision_id":"audit.finding.light-hello-verified-variant",
                "source_zh_cn":"光辉致意","target_vi":"Light Hello","kind":"proper_name",
                "category":"proper_name","action":"lock","note":LIGHT_BASIS,
                **LIGHT_SCOPE,
            }
            previous=next((r for r in rows if r.get("decision_id")==light["decision_id"]),None)
            if previous is None:
                rows.append(light)
            else:
                # The source alias is a scoped Chinese variant. Do not create a
                # competing broad Japanese alias against existing full card names.
                previous.pop("ja", None)
                previous.update(light)
        if before!=json.dumps(payload,ensure_ascii=False,sort_keys=True):
            path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
            changed=True
    path=g/"canonical_findings.json"
    payload=json.loads(path.read_bytes())
    before=json.dumps(payload,ensure_ascii=False,sort_keys=True)
    targets={source:target for source,_,target,_ in GAME_STAKES.values()}
    for row in payload.get("findings",[]):
        if row.get("source_zh_cn") in targets and row.get("finding_id") in {
            "cf-528fb1894e2fccc1","cf-8a048038b0e4d89d",
        }:
            row["suggested_targets_vi"]=[targets[row["source_zh_cn"]]]
            if STAKE_BASIS not in row.get("reasons",[]):
                row.setdefault("reasons",[]).append(STAKE_BASIS)
    if before!=json.dumps(payload,ensure_ascii=False,sort_keys=True):
        path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
        changed=True
    return changed


if __name__=="__main__":
    print(f"nested_alias_context_changed={str(harden()).lower()}")
