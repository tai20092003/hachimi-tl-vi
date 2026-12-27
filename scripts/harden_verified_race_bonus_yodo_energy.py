from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

ENERGY_KEYS = [
    ["SingleModeScenarioFree419043"],["SingleModeScenarioFree419099"],["SingleModeScenarioOnsen194047"],
    *[["238",str(i)] for i in range(9001,9005)],
    ["339","53"],["344","14"],["12892490418033794499"],["4140499507176178648"],
]
def upsert(rows,record,key):
    r=next((r for r in rows if r.get(key)==record[key]),None)
    if r is None:rows.append(record)
    else:r.update(record)

def harden(root:Path=ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/(n+".json") for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    reg=data["term_registry"]["terms"];community=data["ui_community_terms"]["terms"];decisions=data["terminology_reviews"]["decisions"]
    # Already reviewed race identity; JRA's primary race name reading:
    # https://www.jra.go.jp/datafile/tokubetsu/200981.html identifies よどたんきょり.
    # Found exactly four title rows in pinned 28/29/32/33. Preserve the existing
    # scope and extend only the verified categories. Sprint remains strict elsewhere.
    yodo=next(r for r in reg if r.get("id")=="reviewed.race_name.d50a316a1e82")
    yodo_review=next(r for r in decisions if r.get("decision_id")==yodo["review"]["decision_id"])
    if yodo.get("target_vi")!="Yodo Tankyori Stakes":raise ValueError("unexpected existing Yodo race target")
    scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["28"],["29"],["32"],["33"],["111"]],match_mode="contains",invalidation_scope="item")
    for r in (yodo,yodo_review):r.update(scope)
    for rows,term_id in ((reg,"distance.sprint"),(community,"common.distance.sprint")):
        r=next(r for r in rows if r.get("id")==term_id)
        r["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(r.get("exclude_alias_occurrences_within") or []),"淀短距离锦标","淀短距離ステークス"]))
    # All 41 pinned occurrences of these two compounds denote the support/
    # scenario Race Bonus effect: effect table, combo labels, guide, or bonus UI.
    # GameTora global game-data display (e.g. Riko Kashimoto SSR) corroborates
    # exact Race Bonus identity, not a generic race noun.
    bonus_scope=dict(source_paths=["text_data_dict.json","localize_dict.json","hashed_dict.json"],match_mode="contains",invalidation_scope="item")
    basis="Verified all 41 pinned e7776e4 occurrences of 比赛加成/赛事加成 are Race Bonus gameplay effect. Global game-data display https://gametora.com/umamusume/supports/30036-riko-kashimoto and https://uma.guide/guides/support-cards show exact Race Bonus; same support-effect name in pinned category69 guides."
    upsert(community,dict(id="support.race_bonus",category="support_effect",source_aliases=["比赛加成","赛事加成"],preferred="Race Bonus",compact=[],accepted=["Race Bonus"],forbidden=[],require_accepted=True,basis=basis,**bonus_scope),"id")
    upsert(decisions,dict(decision_id="audit.finding.support-race-bonus",source_zh_cn="比赛加成",zh_cn_aliases=["赛事加成"],action="lock",target_vi="Race Bonus",kind="system_label",category="support_effect",note=basis,**bonus_scope),"decision_id")
    race=next(r for r in reg if r.get("id")=="race.generic")
    race["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(race.get("exclude_alias_occurrences_within") or []),"比赛加成","赛事加成"]))
    # Only explicit training Energy consumption UI/condition labels, not racing
    # stamina effects or narrative physical endurance. Exact 11 source keys.
    energy_scope=dict(source_paths=["localize_dict.json","text_data_dict.json","hashed_dict.json"],json_path_prefixes=ENERGY_KEYS,match_mode="contains",invalidation_scope="item")
    upsert(community,dict(id="common.energy.verified_training_consumption",category="training",source_aliases=["体力"],preferred="Energy",accepted=["Energy"],compact=[],forbidden=["Thể lực","thể lực"],require_accepted=True,
                         basis="Pinned explicit training Energy consumption UI, including identical localize SingleModeScenarioFree419099 and hashed 4140499507176178648. Only eleven verified keys; racing stamina deductions and everyday heat/fatigue remain unaffected.",**energy_scope),"id")
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_race_bonus_yodo_energy_changed="+str(harden()).lower())
