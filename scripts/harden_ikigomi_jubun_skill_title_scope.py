from __future__ import annotations

import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# All 45 occurrences in pinned e7776e4 inspected. Exactly seven are the
# named Skill 意気込み十分: 47/202312 and 147/172 2023101-3. The remaining
# 38 are ordinary enthusiastic dialogue, interviews, event titles or calls,
# including Curren Bouquetd'or talking about cleaning the Miho dorm (1134/10010).
SOURCE="干劲十足"
LOCK="reviewed.skill_name.e8560878f504"
DECISION="audit.finding.skill-ikigomi-jubun"
FINDING="cf-d91595f0ee324d4a"
PREFIXES=[["47","202312"]]+[[cat,"202310"+str(i)] for cat in ("147","172") for i in range(1,4)]
SCOPE=dict(source_paths=["text_data_dict.json"],json_path_prefixes=PREFIXES,match_mode="contains",invalidation_scope="item")

def harden(root:Path=ROOT):
    paths={n:root/"glossary"/(n+".json") for n in ("term_registry","terminology_reviews","canonical_findings")}
    data={n:json.loads(p.read_bytes()) for n,p in paths.items()}
    before=json.dumps(data,ensure_ascii=False,sort_keys=True)
    term=next(r for r in data["term_registry"]["terms"] if r.get("id")==LOCK)
    decision=next(r for r in data["terminology_reviews"]["decisions"] if r.get("decision_id")==DECISION)
    note="Verified JP Skill 意気込み十分, pinned 202312. The reviewed target Khí thế tràn đầy is enforced only in the seven named-skill records, not the other 38 narrative/enthusiasm occurrences."
    for r in (term,decision):r.update(SCOPE);r["note"]=note
    row=next(r for r in data["canonical_findings"]["findings"] if r.get("finding_id")==FINDING)
    if row.get("source_zh_cn")!=SOURCE or not row.get("evidence") or not all(e.get("source_path")=="text_data_dict.json" and e.get("json_path") in PREFIXES and e.get("source_text")==SOURCE for e in row["evidence"]):
        raise ValueError("unverified existing Skill finding scope")
    row["json_path_prefixes"]=[list(k) for k in dict.fromkeys(tuple(e["json_path"]) for e in row["evidence"])]
    if before==json.dumps(data,ensure_ascii=False,sort_keys=True):return False
    for n,p in paths.items():p.write_text(json.dumps(data[n],ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    return True

if __name__=="__main__":print("ikigomi_title_scope_changed="+str(harden()).lower())
