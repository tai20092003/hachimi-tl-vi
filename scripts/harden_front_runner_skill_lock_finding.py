"""Align the nine reviewed Front Runner skill locks with their established style label.

Keep the reviewed Vietnamese skill stem and its exact grade punctuation; never apply
a corpus-wide Nige substitution or touch unrelated kinds, names or review history.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = frozenset(("领放弯道○", "领放弯道◎", "领放彷徨", "领放焦躁", "领放牵制",
                    "领放直线○", "领放直线◎", "领放诀窍○", "领放诀窍◎"))


def harden(repo_root: Path = ROOT) -> bool:
    g = repo_root / "glossary"
    community = json.loads((g / "ui_community_terms.json").read_text(encoding="utf-8"))
    rule = next(x for x in community["terms"] if x["id"] == "common.style.front_runner")
    if rule["preferred"] != "Front Runner" or "Nige" not in rule["forbidden"]:
        raise ValueError("Front Runner running-style policy changed; re-review skill names")
    changed = False
    for file, rows in [("term_registry.json", "terms"), ("terminology_reviews.json", "decisions")]:
        path = g / file
        payload = json.loads(path.read_text(encoding="utf-8"))
        dirty = False
        for row in payload[rows]:
            if rows == "terms":
                aliases = row.get("zh_cn") or []
                eligible = row.get("category") == "skill_name" and row.get("locked") and len(aliases) == 1 and aliases[0] in SKILLS
            else:
                eligible = row.get("kind") == "skill_name" and row.get("action") == "lock" and row.get("source_zh_cn") in SKILLS
            if not eligible:
                continue
            words = str(row.get("target_vi") or "").split(" ")
            if "Nige" not in words:
                continue
            row["target_vi"] = " ".join("Front Runner" if x == "Nige" else x for x in words)
            old_note = row.get("note", "").split(". ", 1)[0].rstrip(".")
            row["note"] = (old_note + ". " if old_note else "") + "Use the established Front Runner label for this reviewed skill title."
            dirty = True
        if dirty:
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            changed = True
    return changed


if __name__ == "__main__":
    print(f"front_runner_skill_lock_hardening_changed={harden()}")
