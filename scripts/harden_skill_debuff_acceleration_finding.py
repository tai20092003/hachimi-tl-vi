"""Align graded corner acceleration titles and the verified four debuff family."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORNER = {
    "reviewed.skill_name.7f6e0370c1ec": ("弯道加速○", "Gia Tốc Khúc Cua○", "parallel.ctx-67f8551f77807292-v1.term-0037.07"),
    "reviewed.skill_name.1861720832cf": ("弯道加速×", "Gia Tốc Khúc Cua×", "parallel.ctx-67f8551f77807292-v1.term-0037.06"),
}
DEBUFF = [
    ("居中焦躁", "差し焦り", "Nôn nóng Late Surger", "200901", "late_surger"),
    ("追赶焦躁", "追込焦り", "Nôn nóng End Closer", "200931", "end_closer"),
]


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write_if_changed(path, obj, before):
    if json.dumps(obj, ensure_ascii=False, sort_keys=True) == before:
        return False
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return True


def harden(repo_root: Path = ROOT) -> bool:
    review_path = repo_root / "glossary/terminology_reviews.json"
    registry_path = repo_root / "glossary/term_registry.json"
    community_path = repo_root / "glossary/ui_community_terms.json"
    community = _load(community_path)
    before_community = json.dumps(community, ensure_ascii=False, sort_keys=True)
    style = _load(repo_root / "glossary/skill_name_style.json")
    existing = {x.get("source_zh_cn"): x.get("target_vi") for x in style.get("canonical_examples", [])}
    reviews, registry = _load(review_path), _load(registry_path)
    before_review = json.dumps(reviews, ensure_ascii=False, sort_keys=True)
    before_registry = json.dumps(registry, ensure_ascii=False, sort_keys=True)
    for term_id, (source, target, decision_id) in CORNER.items():
        # Preserve the exact established project style and both grade symbols.
        if existing.get(source) != target:
            raise ValueError(f"unexpected canonical skill style for {source}")
        note = "Verified コーナー加速 grade family; use the established compact project Skill-title example with grade symbol preserved."
        for term in registry["terms"]:
            if term.get("id") == term_id and term.get("zh_cn") == [source] and term.get("locked"):
                term.update(target_vi=target, note=note)
        for row in reviews["decisions"]:
            if row.get("decision_id") == decision_id and row.get("source_zh_cn") == source and row.get("action") == "lock":
                row.update(target_vi=target, note=note, invalidation_scope="item")

    for source, ja, target, game_id, slug in DEBUFF:
        # Existing reviewed 逃げ焦り and 先行焦り titles use Nôn nóng Front Runner /
        # Pace Chaser. The pinned skill locators and game-data reference identify
        # 差し焦り / 追込焦り as the homologous race stamina debuffs, not 掛かり race state.
        row = {
            "decision_id": f"audit.finding.debuff-{slug}-flustered",
            "source_zh_cn": source, "target_vi": target, "ja": [ja],
            "action": "lock", "kind": "skill_name", "category": "skill_name",
            "source_paths": ["text_data_dict.json"],
            "json_path_prefixes": [["147"], ["172"]],
            "invalidation_scope": "item", "match_mode": "contains",
            "note": f"JP locator {game_id}, https://xn--gck1f423k.xn--1bvt37a.tools/skills/{game_id}; this is a skill-specific 焦り stamina debuff, not named 掛かり/Rushed race state. Align the verified 逃げ焦り/先行焦り Vietnamese title family.",
        }
        rows = reviews["decisions"]
        existing_row = next((x for x in rows if x.get("decision_id") == row["decision_id"]), None)
        if existing_row is None:
            rows.append(row)
        else:
            existing_row.update(row)
        term = {
            "id": f"skill.debuff.{slug}.flustered",
            "category": "skill_name", "source_aliases": [source],
            "preferred": target, "accepted": [target], "compact": [], "forbidden": [],
            "require_accepted": True, "invalidation_scope": "item",
            "source_paths": ["text_data_dict.json"], "json_path_prefixes": [["147"], ["172"]],
            "match_mode": "contains", "basis": row["note"],
        }
        prior = next((x for x in community["terms"] if x.get("id") == term["id"]), None)
        if prior is None:
            community["terms"].append(term)
        else:
            prior.update(term)
    changed_community = _write_if_changed(community_path, community, before_community)
    changed_review = _write_if_changed(review_path, reviews, before_review)
    changed_registry = _write_if_changed(registry_path, registry, before_registry)
    return changed_review or changed_registry or changed_community


if __name__ == "__main__":
    print(f"skill_debuff_acceleration_changed={str(harden()).lower()}")
