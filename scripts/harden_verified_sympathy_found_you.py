"""Verified separate Sympathy/Connect titles and exact Air Shakur identity scope."""
from __future__ import annotations

import json
from pathlib import Path

try:
    from scripts.harden_air_shakur_found_you_finding import PATH_PREFIXES as FOUND_YOU_KEYS, BASIS as FOUND_YOU_BASIS
except ModuleNotFoundError:
    from harden_air_shakur_found_you_finding import PATH_PREFIXES as FOUND_YOU_KEYS, BASIS as FOUND_YOU_BASIS

ROOT=Path(__file__).resolve().parents[1]
SYMPATHY_KEYS=[["47","201631"],["48","201631"],["48","201632"],["48","110502211"]]+[
    [c,f"201630{i}"] for c in ("147","172") for i in range(1,4)
]
CONNECT_KEYS=[["47","201632"]]
SYMPATHY_BASIS=(
    "Exact JP Skill ID 201631 シンパシー (Sympathy), condition same_skill_horse_count>=5: "
    "https://umamusu.wiki/Game:Skills/201631. Pinned category147 already uses Đồng cảm. "
    "The quoted base title in its own description, Connect, and 110502211 METI evolution "
    "https://umamusu.wiki/Game:Skills/110502211 refers to this same skill; don't collapse the distinct gold Connect."
)
CONNECT_BASIS=(
    "Exact JP Skill ID 201632 コネクト (Connect): https://umamusu.wiki/Game:Skills/201632; "
    "Turf skill triggers every runner's Sympathy without the normal condition. Preserve distinct Kết Nối; "
    "generic 同调 elsewhere, e.g. text_data_dict category260/1105, remains unscoped."
)


def harden(root:Path=ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    terms=data["term_registry"]["terms"]; community=data["ui_community_terms"]["terms"]
    decisions=data["terminology_reviews"]["decisions"]
    def scope(keys, mode):
        return dict(source_paths=["text_data_dict.json"],json_path_prefixes=keys,
                    match_mode=mode,invalidation_scope="item")
    def upsert(rows,row,key):
        old=next((r for r in rows if r.get(key)==row[key]),None)
        if old is None: rows.append(row)
        else:old.update(row)
    for ident,source,jp,target,keys,mode,basis in (
        ("201631","同理心","シンパシー","Đồng Cảm",SYMPATHY_KEYS,"contains",SYMPATHY_BASIS),
        ("201632","同调","コネクト","Kết Nối",CONNECT_KEYS,"exact",CONNECT_BASIS),
    ):
        assert any(d.get("source_zh_cn")==source and d.get("action")=="defer" for d in decisions),source
        sc=scope(keys,mode)
        upsert(community,dict(id=f"skill.verified_sympathy_connect.{ident}",category="skill_name",
                              source_aliases=[source],preferred=target,compact=[],accepted=[target],
                              forbidden=[],require_accepted=True,basis=basis,**sc),"id")
        upsert(decisions,dict(decision_id=f"audit.finding.skill.sympathy-connect.{ident}",
                              source_zh_cn=source,ja=[jp],action="lock",target_vi=target,
                              kind="skill_name",category="skill_name",note=basis,**sc),"decision_id")
    sc=scope(FOUND_YOU_KEYS,"contains")
    row=next(t for t in terms if t.get("id")=="reviewed.skill_name.e8258913f1f0")
    assert row.get("target_vi")=="…found you." and row.get("locked")
    row.update(sc,note=FOUND_YOU_BASIS)
    row=next(t for t in community if t.get("id")=="skill.air_shakur_found_you")
    assert row.get("preferred")=="…found you."
    row.update(sc,basis=FOUND_YOU_BASIS)
    row=next(t for t in decisions if t.get("decision_id")=="audit.finding.skill-air-shakur-found-you")
    assert row.get("target_vi")=="…found you." and row.get("action")=="lock"
    row.update(sc,note=FOUND_YOU_BASIS)
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_sympathy_found_you_changed="+str(harden()).lower())
