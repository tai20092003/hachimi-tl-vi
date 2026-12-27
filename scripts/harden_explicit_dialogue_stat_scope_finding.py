"""Opt in only ambiguous generic stat/Mood aliases to voice-context enforcement.

Evidence: 28,557 pinned character-system records scanned. Generic 力量 (194)
and 干劲 (155) are predominantly dialogue, and training/status words alone
are not sufficient proof of a named stat. Explicit mechanic phrases still
require the existing player-facing terms.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FIELD="character_dialogue_stat_scope"
VALUE="explicit_mechanic_only"
RULES={
    "term_registry.json":{
        "stat.speed":"Speed", "stat.stamina":"Stamina", "stat.power":"Power",
        "stat.guts":"Guts", "stat.wisdom":"Wit", "state.motivation":"Mood",
    },
    "ui_community_terms.json":{
        "common.stat.speed":"Speed", "common.stat.stamina":"Stamina", "common.stat.power":"Power",
        "common.stat.guts":"Guts", "common.stat.wit":"Wit", "common.state.mood":"Mood",
    },
    "source_bridge_terms.json":{"state.mood":"Mood"},
}


def harden(repo_root: Path=ROOT)->bool:
    changed=False
    for filename,targets in RULES.items():
        path=repo_root/"glossary"/filename
        payload=json.loads(path.read_bytes())
        before=json.dumps(payload,ensure_ascii=False,sort_keys=True)
        for term in payload.get("terms",[]):
            if term.get("id") in targets and term.get("target_vi",term.get("preferred"))==targets[term["id"]]:
                term[FIELD]=VALUE
        if before!=json.dumps(payload,ensure_ascii=False,sort_keys=True):
            path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
            changed=True
    return changed


if __name__=="__main__":
    print(f"explicit_dialogue_stat_scope_changed={str(harden()).lower()}")
