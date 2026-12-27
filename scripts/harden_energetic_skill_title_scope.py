from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TERM="reviewed.skill_name.ab2d05a7eef2"
DECISION="parallel.ctx-67f8551f77807292-v1.term-0071.11"
SCOPE=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","203731"]],match_mode="exact",invalidation_scope="item")
EAGER_TERM="reviewed.skill_name.3ebd507ec266"
EAGER_DECISION="parallel.ctx-67f8551f77807292-v1.term-0081.05"
EAGER_SCOPE=dict(source_paths=["text_data_dict.json"],json_path_prefixes=[["47","203732"]]+[[cat,"203730"+str(i)] for cat in ("147","172") for i in range(1,4)],match_mode="contains",invalidation_scope="item")

def harden(root:Path=ROOT):
    changed=False
    # All 9 pinned occurrences of 精力充沛 inspected; only 47/203731 is
    # named Skill エネルギッシュ. Other eight are ordinary enthusiasm.
    # All 29 pinned 起劲 occurrences inspected: only seven title/factor rows
    # are 張り切り; 22 ordinary uses include negative 提不起劲 (lack of drive).
    for file,rows,key,pairs in (
        ("term_registry.json","terms","id",((TERM,SCOPE,"Đầy sức sống"),(EAGER_TERM,EAGER_SCOPE,"Hăng hái"))),
        ("terminology_reviews.json","decisions","decision_id",((DECISION,SCOPE,"Đầy sức sống"),(EAGER_DECISION,EAGER_SCOPE,"Hăng hái"))),
    ):
        p=root/"glossary"/file;d=json.loads(p.read_bytes());before=json.dumps(d,ensure_ascii=False,sort_keys=True)
        for value,scope,target in pairs:
            r=next(r for r in d[rows] if r.get(key)==value)
            if r.get("target_vi")!=target:raise ValueError("unexpected energetic canonical target")
            r.update(scope)
        if before!=json.dumps(d,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n");changed=True
    return changed

if __name__=="__main__":print("energetic_skill_scope_changed="+str(harden()).lower())
