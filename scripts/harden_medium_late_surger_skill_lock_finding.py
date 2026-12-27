"""Align nine exact Skill-title locks with Medium/Late Surger terminology.

Retain the reviewed Vietnamese title stem and its grade punctuation. Never
replace a generic word/phrase in other contexts, prose or unrelated names.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = [('d9dba0e68a51', '中距离弯道○', 'Khúc cua Cự ly trung bình○', 'Khúc cua Medium○', '0012.02'), ('6038600fa427', '中距离弯道◎', 'Khúc cua Cự ly trung bình◎', 'Khúc cua Medium◎', '0012.03'), ('7ea02e89037d', '中距离直线○', 'Đường thẳng Cự ly trung bình○', 'Đường thẳng Medium○', '0012.04'), ('48a44705b163', '中距离直线◎', 'Đường thẳng Cự ly trung bình◎', 'Đường thẳng Medium◎', '0012.05'), ('74fdbecde176', '居中弯道○', 'Khúc cua Sashi○', 'Khúc cua Late Surger○', '0034.09'), ('dff6ffc86fbf', '居中弯道◎', 'Khúc cua Sashi◎', 'Khúc cua Late Surger◎', '0034.10'), ('5b3f8f219da8', '居中直线○', 'Đường thẳng Sashi○', 'Đường thẳng Late Surger○', '0034.14'), ('3319e1f5bbf9', '居中直线◎', 'Đường thẳng Sashi◎', 'Đường thẳng Late Surger◎', '0034.15'), ('20f748cbe61d', '居中诀窍◎', 'Mẹo Sashi◎', 'Mẹo Late Surger◎', '0034.17')]


def harden(repo_root: Path=ROOT) -> bool:
    glossary=repo_root / "glossary"
    community=json.loads((glossary/"ui_community_terms.json").read_bytes())
    terms={r.get("id"): r for r in community["terms"]}
    if terms.get("common.distance.medium",{}).get("preferred") != "Medium" or terms.get("common.style.late_surger",{}).get("preferred") != "Late Surger":
        raise ValueError("Player-facing distance or style canon changed; re-review the nine Skill locks.")
    changed=False
    for name,key in (("term_registry.json","terms"),("terminology_reviews.json","decisions")):
        path=glossary/name
        obj=json.loads(path.read_bytes())
        before=json.dumps(obj,ensure_ascii=False,sort_keys=True)
        ids={r.get("id" if key=="terms" else "decision_id"):r for r in obj[key]}
        for digest,alias,old,target,decision in SKILLS:
            id="reviewed.skill_name."+digest if key=="terms" else "parallel.ctx-67f8551f77807292-v1.term-"+decision
            row=ids.get(id)
            if row is None:
                continue
            if key=="terms":
                valid=row.get("locked") and row.get("category") in {"skill","skill_name"} and row.get("zh_cn")==[alias]
            else:
                valid=row.get("action")=="lock" and row.get("kind")=="skill_name" and row.get("source_zh_cn")==alias
            if not valid or row.get("target_vi") not in (old,target):
                raise ValueError(f"Known Skill lock {id} changed; re-review its live evidence")
            row["target_vi"]=target
            row["invalidation_scope"]="item"
            note="Align only the player-facing Medium/Late Surger label; preserve the verified Skill stem and grade symbol."
            if note not in row.get("note",""):
                row["note"]=(row.get("note","")+" "+note).strip()
        if before!=json.dumps(obj,ensure_ascii=False,sort_keys=True):
            path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
            changed=True
    return changed


if __name__=="__main__":
    print(f"medium_late_surger_skill_lock_changed={str(harden()).lower()}")
