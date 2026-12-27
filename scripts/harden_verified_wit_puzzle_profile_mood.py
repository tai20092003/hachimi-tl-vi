from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

# Only one pinned occurrence each: text_data 165/1143 (解智力扣, solve an
# interlocking puzzle) and 166/1104 (a profile habit: putting on earmuffs).
RULES={
    "term_registry.json":{"stat.wisdom":["智力扣"],"state.motivation":["换衣服时最后带上耳罩，充满了干劲"]},
    "ui_community_terms.json":{"common.stat.wit":["智力扣"],"common.state.mood":["换衣服时最后带上耳罩，充满了干劲"]},
    "source_bridge_terms.json":{"state.mood":["换衣服时最后带上耳罩，充满了干劲"]},
}
def harden(root:Path=ROOT):
    changed=False
    for file,rules in RULES.items():
        p=root/"glossary"/file;d=json.loads(p.read_bytes());before=json.dumps(d,ensure_ascii=False,sort_keys=True)
        for term_id,phrases in rules.items():
            term=next(r for r in d["terms"] if r.get("id")==term_id)
            term["exclude_alias_occurrences_within"]=list(dict.fromkeys([*(term.get("exclude_alias_occurrences_within") or []),*phrases]))
            if term_id=="common.stat.wit":
                term["exclude_source_contains"]=[s for s in term.get("exclude_source_contains",[]) if s!="智力扣"]
        if before!=json.dumps(d,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n");changed=True
    return changed

if __name__=="__main__":print("wit_puzzle_profile_mood_changed="+str(harden()).lower())
