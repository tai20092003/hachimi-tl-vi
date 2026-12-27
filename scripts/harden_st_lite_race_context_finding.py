"""Separate JRA St. Lite Kinen from the game's Saint Lite character identity."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RACE_ALIASES = ["圣列特纪念", "圣烈特纪念"]
# All 25 occurrences in recovered pinned queue e7776e4: race names, conditions,
# event titles, and one exact hashed record. The unobserved 圣赖特纪念 is not added.
RACE_PREFIXES = [
    [category] for category in ("28", "29", "32", "33", "36", "38", "67", "111", "131", "181", "190", "10018063918181406584")
]
BASIS = (
    "Pinned queue e7776e4 contains 17 圣列特纪念 and 8 圣烈特纪念 race references; "
    "JRA https://japanracing.jp/en/racing/schedule/graded/list/2026/0913stlite-kinen.html "
    "identifies the race St. Lite Kinen, distinct from Cygames character Saint Lite "
    "https://umamusume.jp/character/saintlite/. Mask the two full race-name spans only "
    "when checking a nested character alias, never a separate character occurrence."
)
SCOPE = {
    "source_paths": ["text_data_dict.json", "hashed_dict.json"],
    "json_path_prefixes": RACE_PREFIXES,
    "match_mode": "contains",
    "invalidation_scope": "item",
}
RACE_COMMUNITY = {
    "id": "race.st_lite_kinen.name",
    "category": "race_name",
    "source_aliases": RACE_ALIASES,
    "preferred": "St. Lite Kinen",
    "accepted": ["St. Lite Kinen"],
    "compact": [],
    "forbidden": [],
    "require_accepted": True,
    "basis": BASIS,
    **SCOPE,
}


def harden(repo_root: Path = ROOT) -> bool:
    g = repo_root / "glossary"
    changed = False
    for name, key in (("term_registry.json","terms"), ("terminology_reviews.json","decisions"), ("ui_community_terms.json","terms")):
        path = g / name
        payload = json.loads(path.read_bytes())
        before = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        rows = payload[key]
        if name == "term_registry.json":
            for row in rows:
                if row.get("id") == "character.saint_lite" and row.get("target_vi") == "Saint Lite":
                    row["exclude_alias_occurrences_within"] = RACE_ALIASES
                    row["invalidation_scope"] = "item"
                elif row.get("id") == "race.st_lite_kinen" and row.get("target_vi") == "St. Lite Kinen":
                    row.update(zh_cn=RACE_ALIASES, **SCOPE, note=BASIS)
        elif name == "terminology_reviews.json":
            for row in rows:
                if row.get("term_id") == "character.saint_lite" and row.get("target_vi") == "Saint Lite":
                    row["exclude_alias_occurrences_within"] = RACE_ALIASES
                    row["invalidation_scope"] = "item"
                elif row.get("term_id") == "race.st_lite_kinen" and row.get("target_vi") == "St. Lite Kinen":
                    row.update(zh_cn_aliases=["圣烈特纪念"], **SCOPE, note=BASIS)
        else:
            row = next((r for r in rows if r.get("id")==RACE_COMMUNITY["id"]), None)
            if row is None:
                rows.append(RACE_COMMUNITY)
            else:
                row.update(RACE_COMMUNITY)
        if before != json.dumps(payload, ensure_ascii=False, sort_keys=True):
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
            changed = True
    return changed


if __name__ == "__main__":
    print(f"st_lite_race_context_changed={str(harden()).lower()}")
