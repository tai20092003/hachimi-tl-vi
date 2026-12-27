from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

# Exact pinned queue phrases, never a blanket category exemption.
# 119/61 and 679/30 describe the power proving dreams came true, not the stat.
# 579/42 interviews refer to perseverance, 638/47 asks about running technique.
# 121/45+46 are the full Senior Autumn Triple Crown title, existing canonical.
MASKS={
    "term_registry.json":{
        "stat.power":["辉煌力量"],
        "stat.guts":["不轻言放弃的毅力"],
        "style.generic":["重新检视了自己跑法"],
        "race.class.senior.race_text":["古马级秋三冠"],
    },
    "ui_community_terms.json":{
        "common.stat.power":["辉煌力量"],
        "common.stat.guts":["不轻言放弃的毅力"],
        "common.style":["重新检视了自己跑法"],
    },
}

def harden(root: Path=ROOT):
    changed=False
    for name,rules in MASKS.items():
        path=root/"glossary"/name
        data=json.loads(path.read_bytes())
        before=json.dumps(data,sort_keys=True,ensure_ascii=False)
        terms=data["terms"]
        for term_id,phrases in rules.items():
            row=next((r for r in terms if r.get("id")==term_id),None)
            if row is None: raise ValueError(f"missing term {term_id}")
            row["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(row.get("exclude_alias_occurrences_within") or []),*phrases]))
        if name=="ui_community_terms.json":
            row=next((r for r in terms if r.get("id")=="achievement.senior_autumn_triple_crown"),None)
            if row is None: raise ValueError("missing Senior Autumn Triple Crown rule")
            row["source_aliases"]=list(dict.fromkeys([*row["source_aliases"],"秋季古马三冠"]))
        if before!=json.dumps(data,sort_keys=True,ensure_ascii=False):
            path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
            changed=True
    return changed

if __name__=="__main__":print("verified_narrative_achievement_changed="+str(harden()).lower())
