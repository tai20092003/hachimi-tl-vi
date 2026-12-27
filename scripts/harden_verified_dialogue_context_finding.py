"""Keep verified narrative phrases distinct from their homonymous system labels."""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
# Verified pinned event/character-system source excerpts, not generic keyword bans.
MOOD_PHRASES=["太有干劲，被宠过头了","个个都充满了干劲呢"]
VOW_TITLES=["不可动摇的热血誓言・短距离","不可动摇的热血誓言・英里"]


def _extend(row,values):
    key="exclude_alias_occurrences_within"
    row[key]=list(dict.fromkeys([*row.get(key,[]),*values]))


def harden(repo_root: Path=ROOT)->bool:
    g=repo_root/"glossary"
    changed=False
    for filename in ("term_registry.json","ui_community_terms.json","source_bridge_terms.json","terminology_reviews.json","characters.json"):
        p=g/filename
        d=json.loads(p.read_bytes())
        before=json.dumps(d,ensure_ascii=False,sort_keys=True)
        if filename=="characters.json":
            row=d.get("characters",{}).get("1095")
            if isinstance(row,dict) and row.get("canonical")=="Believe" and "信念" in row.get("zh_cn",[]):
                _extend(row,["怀有强烈的信念"])
        elif filename=="terminology_reviews.json":
            for row in d.get("decisions",[]):
                if row.get("decision_id")=="audit.finding.condition-biko-pegasus-passionate-vow-family" and row.get("target_vi")=="Passionate Vow":
                    _extend(row,VOW_TITLES)
        else:
            for row in d.get("terms",[]):
                id=row.get("id")
                if id in ("common.state.mood","state.mood","state.motivation"):
                    _extend(row,[*MOOD_PHRASES,"干劲十足"])
                elif id=="reviewed.condition.5fc822b4cdf2" and row.get("target_vi")=="Passionate Vow":
                    _extend(row,VOW_TITLES)
                elif id=="surface.turf" and row.get("target_vi")=="Turf":
                    _extend(row,["伪装成草地"])
        if before!=json.dumps(d,ensure_ascii=False,sort_keys=True):
            p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
            changed=True
    return changed


if __name__=="__main__":
    print(f"dialogue_and_condition_scope_changed={str(harden()).lower()}")
