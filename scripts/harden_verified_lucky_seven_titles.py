from __future__ import annotations

"""Exact official Super Lucky Seven, distinct from reviewed Lucky Seven."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def harden(root: Path = ROOT):
    names=("term_registry","ui_community_terms","terminology_reviews")
    paths={n:root/"glossary"/f"{n}.json" for n in names}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    terms=data["term_registry"]["terms"]; decisions=data["terminology_reviews"]["decisions"]; community=data["ui_community_terms"]["terms"]
    base=next(r for r in terms if r.get("id")=="reviewed.skill_name.050f95956fcc")
    assert base.get("locked") and base.get("target_vi")=="Lucky Seven"
    assert any(d.get("source_zh_cn")=="豪运7号" and d.get("action")=="defer" for d in decisions)
    scope=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","201561"]],match_mode="exact",invalidation_scope="item")
    basis=("Cygames explicitly lists スーパーラッキーセブン and ラッキーセブン https://umamusume.jp/news/detail?id=3413; "
           "exact Global Skill 201561 https://umamusu.wiki/Game:Skills/201561. Preserve official Super Lucky Seven, "
           "matching distinct existing Lucky Seven 201562; only exact gold title key.")
    def upsert(rows,row,key):
        old=next((r for r in rows if r.get(key)==row[key]),None)
        if old is None:rows.append(row)
        else:old.update(row)
    upsert(community,dict(id="skill.super_lucky_seven.201561",category="skill_name",source_aliases=["豪运7号"],
                          preferred="Super Lucky Seven",compact=[],accepted=["Super Lucky Seven"],forbidden=[],
                          require_accepted=True,basis=basis,**scope),"id")
    upsert(decisions,dict(decision_id="audit.finding.skill.super_lucky_seven.201561",source_zh_cn="豪运7号",
                          ja=["スーパーラッキーセブン"],action="lock",target_vi="Super Lucky Seven",
                          kind="skill_name",category="skill_name",note=basis,**scope),"decision_id")
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True


if __name__=="__main__":
    print("verified_lucky_seven_titles_changed="+str(harden()).lower())
