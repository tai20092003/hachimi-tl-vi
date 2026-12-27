from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

SOURCE="凹凸马蹄"
TARGET="Móng Tay Đính Nổi"
RISK="bridge.skill.dekoboko_nail"
TERM="skill.dekoboko_nail.title47"
SCOPE=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","201801"]],match_mode="exact",invalidation_scope="item")
BASIS=("Pinned e7776e4 has exactly one source occurrence 47/201801. JP Skill 凸凹ネイル is verified by game data https://umamusu.wiki/Game:Skills/201801; its visual meaning is raised/3D nail art, not hoof. Official Cygames Tosen Jordan profile https://umamusume.jp/character/tosenjordan directly confirms fashion nails and care after a broken nail. Preserve the character-specific nail-art joke, not Chinese horseshoe substitution.")

def upsert(rows,record,key):
    r=next((r for r in rows if r.get(key)==record[key]),None)
    if r is None:rows.append(record)
    else:r.update(record)

def harden(root:Path=ROOT):
    names=("ui_community_terms","terminology_reviews","source_bridge_terms")
    paths={n:root/"glossary"/(n+".json") for n in names};data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,sort_keys=True,ensure_ascii=False)
    upsert(data["ui_community_terms"]["terms"],dict(id=TERM,category="skill_name",source_aliases=[SOURCE],preferred=TARGET,compact=[],accepted=[TARGET],forbidden=["Móng ngựa"],require_accepted=True,basis=BASIS,**SCOPE),"id")
    upsert(data["terminology_reviews"]["decisions"],dict(decision_id="audit.finding.skill-dekoboko-nail",source_zh_cn=SOURCE,action="lock",target_vi=TARGET,kind="skill_name",category="skill_name",ja=["凸凹ネイル"],note=BASIS,**SCOPE),"decision_id")
    bridge=data["source_bridge_terms"];risks=bridge["untrusted_sources"];resolved=bridge.setdefault("resolved_sources",[])
    old=next((r for r in risks if r.get("id")==RISK),None)
    if old is not None:
        if old.get("zh_cn_exact")!=[SOURCE] or old.get("mode")!="defer_until_canonical":raise ValueError("unexpected risk identity")
        record=dict(old)
        record.update(resolution="canonical_verified",canonical_term_id=TERM,canonical_target=TARGET,source_path="text_data_dict.json",json_path_prefixes=SCOPE["json_path_prefixes"],resolution_note=BASIS)
        resolved.append(record);risks.remove(old)
    elif not any(r.get("id")==RISK and r.get("canonical_target")==TARGET for r in resolved):
        raise ValueError("missing historical risk evidence")
    if before==json.dumps(data,sort_keys=True,ensure_ascii=False):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("verified_dekoboko_nail_bridge_changed="+str(harden()).lower())
