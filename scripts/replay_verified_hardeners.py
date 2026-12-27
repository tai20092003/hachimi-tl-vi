"""Replay explicitly verified terminology hardeners in their reviewed precedence.

The original *_finding.py loop is retained by both workflows. The later
verified scope hardeners must run afterwards; alphabetical discovery alone
can silently undo those decisions. A newly introduced verified hardener must
be placed deliberately in this registry before either workflow can publish.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ORDER = (
    "harden_verified_owner_jp_skill_titles",
    "harden_verified_title_metadata",
    "harden_verified_individual_skill_titles",
    "harden_verified_narrative_and_achievement_context",
    "harden_verified_profile_swimming_card_context",
    "harden_ikigomi_jubun_skill_title_scope",
    "harden_verified_voice_running_style_context",
    "harden_verified_wit_puzzle_profile_mood",
    "harden_resolved_frontline_target_bridge",
    "harden_energetic_skill_title_scope",
    "harden_verified_variant_skill_titles",
    "harden_verified_dekoboko_nail_bridge",
    "harden_verified_veteran_umamusume",
    "harden_verified_race_bonus_yodo_energy",
    "harden_verified_legend_races_aliases",
    "harden_verified_idiom_skill_scopes",
    "harden_verified_jewel_coexistence",
    "harden_verified_voice_compound_masks",
    "harden_verified_remaining_variant_titles",
    "harden_verified_remaining_song_metadata",
    "harden_verified_tiara_ramen_condition",
    "harden_verified_secondary_voice_contexts",
    "harden_verified_team_history_mecha",
    "harden_verified_ranzen_improvement_contexts",
    "harden_verified_belief_concepts",
    "harden_verified_vivlos_desert_jewel",
    "harden_verified_standalone_skill_collisions",
    # The older yumori_washin hardener also addresses this rule. Retain the
    # later verified context/basis, including its exact worker fingerprint.
    "harden_wonder_acute_yumori_wagokoro_finding",
    "harden_verified_jp_skill_identity",
    "harden_verified_condor_collaborative_grades",
    "harden_verified_named_skill_scope",
    "harden_verified_kitasan_vanguard_scope",
    "harden_verified_runner_horsepower",
    "harden_verified_lucky_seven_titles",
    "harden_verified_sympathy_found_you",
    "harden_verified_global_costume_titles",
    "harden_verified_skill_pair_consistency",
    "harden_verified_tutorial_veteran_manga",
    "harden_verified_promo_brand_spark_scope",
    "harden_verified_linked_skill_titles",
    "harden_verified_race_mechanics",
    "harden_verified_achievement_exchange_maiden",
    "harden_verified_mecha_scenario_identity",
)
COMPILE_AFTER: frozenset[str] = frozenset({
    "harden_verified_jp_skill_identity",
    "harden_verified_condor_collaborative_grades",
    "harden_verified_named_skill_scope",
    "harden_verified_kitasan_vanguard_scope",
    "harden_verified_runner_horsepower",
    "harden_verified_lucky_seven_titles",
    "harden_verified_sympathy_found_you",
    "harden_verified_global_costume_titles",
    "harden_verified_skill_pair_consistency",
    "harden_verified_tutorial_veteran_manga",
    "harden_verified_promo_brand_spark_scope",
    "harden_verified_linked_skill_titles",
    "harden_verified_race_mechanics",
    "harden_verified_achievement_exchange_maiden",
    "harden_verified_mecha_scenario_identity",
})
REVIEW_PATH = Path("glossary/terminology_reviews.json")


def checked_order(root: Path) -> tuple[str, ...]:
    candidates = {
        p.stem for p in (root / "scripts").glob("harden_verified_*.py")
        if not p.stem.endswith("_finding")
    }
    if len(set(ORDER)) != len(ORDER) or not COMPILE_AFTER.issubset(ORDER):
        raise ValueError("Duplicate precedence or unknown compile checkpoint")
    missing = candidates - set(ORDER)
    absent = {name for name in ORDER if not (root / "scripts" / f"{name}.py").is_file()}
    if missing or absent:
        raise ValueError(f"Verified hardener order incomplete: unregistered={sorted(missing)}, missing_files={sorted(absent)}")
    return ORDER


def _decision_map(raw: bytes) -> tuple[dict, dict] | None:
    """Return strictly unique decision IDs and unchanged top-level metadata."""
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("decisions"), list):
        return None
    rows = data["decisions"]
    keys: dict = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("decision_id"), str):
            return None
        key = row["decision_id"]
        if not key or key in keys:
            return None
        keys[key] = row
    return {key: value for key, value in data.items() if key != "decisions"}, keys


def preserve_exact_order(root: Path) -> bool:
    """Drop order-only churn; never restore a changed/added/removed decision."""
    old = subprocess.check_output(["git", "show", f"HEAD:{REVIEW_PATH.as_posix()}"], cwd=root)
    path = root / REVIEW_PATH
    new = path.read_bytes()
    if new == old:
        return False
    before, after = _decision_map(old), _decision_map(new)
    if before is None or after is None or before != after:
        return False
    path.write_bytes(old)
    return True


def replay(root: Path = ROOT) -> None:
    order = checked_order(root)  # check the whole registry before changing anything
    applied = False
    for name in order:
        print(f"Replaying reviewed precedence: {name}", flush=True)
        subprocess.run([sys.executable, f"scripts/{name}.py"], cwd=root, check=True)
        applied = name in COMPILE_AFTER
        if applied:
            subprocess.run([sys.executable, "scripts/apply_terminology_reviews.py"], cwd=root, check=True)
    if not applied:
        subprocess.run([sys.executable, "scripts/apply_terminology_reviews.py"], cwd=root, check=True)
    if preserve_exact_order(root):
        print("Ignored decision ordering-only churn.", flush=True)


if __name__ == "__main__":
    replay()
