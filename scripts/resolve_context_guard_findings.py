from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from typing import Any

try:
    from scripts.translation_review_common import (
        community_term_matches,
        load_community_terms,
        load_locked_terms,
        locked_term_matches,
    )
except ModuleNotFoundError:
    from translation_review_common import (  # type: ignore[no-redef]
        community_term_matches,
        load_community_terms,
        load_locked_terms,
        locked_term_matches,
    )


try:
    from scripts.harden_dec28_exact_residual_scopes import EVIDENCE
except ModuleNotFoundError:
    from harden_dec28_exact_residual_scopes import EVIDENCE

ROOT = Path(__file__).resolve().parents[1]
POWER_CONTEXT_GUARD_IDS = {
    "cf-09030893aa309ee4",
    "cf-36e967229329369e",
    "cf-183dbea74ee91b48",
    "cf-202e7752f9b0d511",
    "cf-315321f8842a0d81",
    "cf-14defc3b38d1efcd",
    "cf-1606ab03065110f0",
    "cf-2549c5753263451d",
    "cf-40320a059fe422c5",
    "cf-418e723cca9d411b",
    "cf-47c737cc38fc1f48",
    "cf-53deea84a131c5c1",
    "cf-6c3f59017815c1e9",
    "cf-9acf7ae6c0c968ce",
    "cf-9e20bab99a663608",
    "cf-a6c1bdfd933a9e86",
    "cf-a8c99a7184b30629",
    "cf-c2b4254feb56171f",
    "cf-d7f5148da47b8e7f",
    "cf-df66d1828a60839c",
}


GUARDS = {
    # Legacy registry lock used to overmatch despite the scoped community rule.
    "cf-686ddf1a179a5f1b": {
        "layer": "locked", "term_id": "reviewed.system_label.841121610784", "target_vi": "Rushed",
    },
    "cf-c4a76ea44ed6e8ed": {
        "layer": "locked", "term_id": "reviewed.system_label.841121610784", "target_vi": "Rushed",
    },
    "cf-0477e3b1d68a9798": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.0be1f248cf96",
        "target_vi": "Nở rộ",
    },
    "cf-04aeb4f2712eb3c6": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.5907479481a9",
        "target_vi": "Dốc hết sức",
    },
    "cf-05ee17c3f625371f": {
        "layer": "community",
        "term_id": "race_state.rushed.text131",
        "target_vi": "Rushed",
    },
    # Regenerated profile-prose equivalent of the same Rushed overmatch. The
    # gameplay rule is already restricted to category 131; category 167 profile
    # prose must stay ordinary Vietnamese instead of inheriting the system label.
    "cf-47277b7ddd4be78f": {
        "layer": "community",
        "term_id": "race_state.rushed.text131",
        "target_vi": "Rushed",
    },
    "cf-02cb6811d87107a6": {
        "layer": "locked",
        "term_id": "reviewed.race_name.b4e4d79a5f98",
        "target_vi": "Queen Cup",
    },
    "cf-082d75bb73b709c6": {
        "layer": "locked",
        "term_id": "reviewed.race_name.7f4db72c4873",
        "target_vi": "Mainichi Hai",
    },
    "cf-15798cd76b70746c": {
        "layer": "locked",
        "term_id": "reviewed.race_name.b4e4d79a5f98",
        "target_vi": "Queen Cup",
    },
    "cf-1bd479584e40d767": {
        "layer": "locked",
        "term_id": "skill.righteous_path",
        "target_vi": "Chính đạo",
    },
    "cf-251ca78d8992cf8d": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.3346bd209f49",
        "target_vi": "Nhịp tim rộn ràng",
    },
    # Regenerated equivalent of the same category-128 心动 prose overmatch. The
    # hardener excludes the full song description, and the resolver still proves
    # that this locked Skill rule no longer matches the finding evidence.
    "cf-7b678d0f1ed3e725": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.3346bd209f49",
        "target_vi": "Nhịp tim rộn ràng",
    },
    "cf-234800d40ef253ed": {
        "layer": "locked",
        "term_id": "reviewed.race_name.d7261f9f3232",
        "target_vi": "Challenge Cup",
    },
    "cf-2b8709d527abc360": {
        "layer": "locked",
        "term_id": "race.generic",
        "target_vi": "Cuộc đua",
    },
    "cf-552896cb4b769204": {
        "layer": "locked",
        "term_id": "race.generic",
        "target_vi": "Cuộc đua",
    },
    "cf-5d23e532c5359881": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-a4af27bf832dd765": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-f6a4d26b3bc63f7c": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-ecde28dd625ae647": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-5204eca8a2e00ad5": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-cde74f30fa07e6a6": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-2a3675dd079cad04": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-03be28442492e3b1": {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    },
    "cf-daad507f1b0d4acc": {
        "layer": "community",
        "term_id": "common.stat.speed",
        "target_vi": "Speed",
    },
    "cf-f6302c57277dc9bc": {
        "layer": "community",
        "term_id": "common.world.umamusume",
        "target_vi": "Mã Nương",
    },
    "cf-d1bcaa0ab582cbdf": {
        "layer": "locked",
        "term_id": "currency.jewel",
        "target_vi": "Jewel",
    },
    "cf-97e98b6571188de5": {
        "layer": "locked",
        "term_id": "reviewed.condition.97c2a1f26a21",
        "target_vi": "Recovery Spirit",
    },
    "cf-4247246a96780f8b": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.5dffb471df59",
        "target_vi": "Đổi mới",
    },
    "cf-b4ddf0728febc08f": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.e778cffef185",
        "target_vi": "Một bước vượt lên",
    },
    "cf-a54e17e1f89443be": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.1c68057834c9",
        "target_vi": "Khải hoàn",
    },
    "cf-857f68c97ee8efed": {
        "layer": "locked",
        "term_id": "skill.201072",
        "target_vi": "Không chịu thua",
    },
    "cf-1db30364f26517a5": {
        "layer": "community",
        "term_id": "common.distance.long",
        "target_vi": "Long",
    },
    "cf-8faece2c0770dea4": {
        "layer": "locked",
        "term_id": "reviewed.skill_name.b10fa1bb5f44",
        "target_vi": "Cự ly tiêu chuẩn ○",
    },
    # Regenerated Initial Friendship overmatch. The finding is about the generic
    # Friendship Gauge matcher leaking into the narrower 初始牵绊值 compound; the
    # permanent hardener excludes that compound. Resolve only while live evidence
    # proves the generic gauge term no longer matches it.
    "cf-375c57aaf697bbff": {
        "layer": "community",
        "term_id": "common.friendship_gauge.support_effects",
        "target_vi": "Friendship Gauge",
    },
    # Regenerated review findings may key the same overmatch by the excluded
    # compound (超长距离) rather than by the nested generic alias (长距离). Keep
    # both semantic incarnations tied to the same proven context guard.
    "cf-072fd00f345e81cb": {
        "layer": "community",
        "term_id": "common.distance.long",
        "target_vi": "Long",
    },
    "cf-fbbcf5f4a79f6cf8": {
        "layer": "community",
        "term_id": "common.stat.wit",
        "target_vi": "Wit",
    },
    # Regenerated equivalent of the 智力扣 puzzle overmatch guard.
    "cf-9758a6327ee17eae": {
        "layer": "community",
        "term_id": "common.stat.wit",
        "target_vi": "Wit",
    },
    # Current exact-label incarnation of the same 解智力扣 puzzle overmatch.
    "cf-745d26a40739b272": {
        "layer": "community",
        "term_id": "common.stat.wit",
        "target_vi": "Wit",
    },
}

for _finding_id in POWER_CONTEXT_GUARD_IDS:
    # These regenerated findings all report the same Power-stat overmatch. The
    # resolver still verifies every evidence row against the live rule, so merely
    # registering an ID never closes a finding whose Power matcher is still active.
    GUARDS.setdefault(_finding_id, {
        "layer": "community",
        "term_id": "common.stat.power",
        "target_vi": "Power",
    })

GUARDS.update({
    "cf-1daec5ebd9895c48": {
        "layer": "community",
        "term_id": "common.stat.guts",
        "target_vi": "Guts",
    },
    "cf-9d903a48b310ef86": {
        "layer": "community",
        "term_id": "common.stat.speed",
        "target_vi": "Speed",
    },
    "cf-b1060c0332f450d8": {
        "layer": "community",
        "term_id": "common.stat.speed",
        "target_vi": "Speed",
    },
    "cf-9844f9093f379eac": {
        "layer": "community",
        "term_id": "common.world.umamusume",
        "target_vi": "Mã Nương",
    },
    "cf-187d58b59b5dc9be": {
        "layer": "locked",
        "term_id": "race.generic",
        "target_vi": "Cuộc đua",
    },
})

# Some worker findings were reported with source_path-wide scope even though all
# durable evidence belongs to a narrower canonical UI category. Positive evidence
# guards resolve such a finding only when every evidence row is currently covered
# by the named live term. Canonical refresh resets resolutions before this pass,
# so any future evidence outside the proven scope automatically reopens the finding.
POSITIVE_EVIDENCE_GUARDS = {
    # Standalone Spark modifier no longer applies to the compound gameplay
    # category Unique Skill. Every report must still match the established
    # complete compound, so unrelated future evidence remains open.
    "cf-a7be9f83900b3af8": {
        "layer": "locked",
        "term_id": "skill.unique",
        "target_vi": "Unique Skill",
    },
    # Source-path-wide Fuchu race finding. The locked full-race rule is intentionally
    # scoped to known race-name categories, so canonical refresh cannot cover a
    # scope-wide finding directly. Prove every durable evidence row against the
    # exact locked race before restoring the canonical resolution.
    "cf-58532e4b9d8093de": {
        "layer": "locked",
        "term_id": "reviewed.race_name.bd3f8b5cf8a0",
        "target_vi": "Fuchu Uma Musume Stakes",
    },
    # Regenerated Kyoto race-identity finding. Canonical refresh cannot infer the
    # target from an empty suggestion set, so prove the full locked race against
    # every evidence row before restoring the resolution after stale review merges.
    "cf-0993bf93e2686eab": {
        "layer": "locked",
        "term_id": "race.kyoto_himba_stakes",
        "target_vi": "Kyoto Uma Musume Stakes",
    },
    "cf-55673a272df0aaae": {
        "layer": "community",
        "term_id": "common.friendship_gauge.support_effects",
        "target_vi": "Friendship Gauge",
    },
}


def _load(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def _key(item: dict[str, Any]) -> str | None:
    raw_path = item.get("json_path")
    if item.get("source_path") == "localize_dict.json" and isinstance(raw_path, list) and raw_path:
        return str(raw_path[-1])
    return None


def _guard_matches_item(
    item: dict[str, Any],
    guard: dict[str, str],
    community_terms: list[dict[str, Any]],
    locked_terms: list[dict[str, Any]],
) -> bool:
    source = str(item.get("source_text") or "")
    target = str(item.get("current_text") or "")
    source_path = str(item.get("source_path") or "") or None
    json_path = item.get("json_path") if isinstance(item.get("json_path"), list) else None
    if guard["layer"] == "community":
        matches = community_term_matches(
            _key(item), source, target, community_terms,
            source_path=source_path, json_path=json_path,
        )
    else:
        matches = locked_term_matches(
            source, target, locked_terms,
            key=_key(item), source_path=source_path, json_path=json_path,
        )
    term_id = str(guard["term_id"])
    return any(str(match.get("id") or "") == term_id for match in matches)


def resolve(repo_root: Path = ROOT, *, ledger: dict[str, Any] | None = None) -> bool:
    path = repo_root / "glossary" / "canonical_findings.json"
    payload = _load(path) if ledger is None else ledger
    community_terms = load_community_terms(repo_root)
    locked_terms = load_locked_terms(repo_root)
    before = json.dumps(payload, ensure_ascii=False, sort_keys=True)

    for finding in payload.get("findings", []):
        if not isinstance(finding, dict):
            continue
        finding_id = str(finding.get("finding_id") or "")
        evidence = [item for item in finding.get("evidence", []) if isinstance(item, dict)]
        if finding_id in EVIDENCE:

            term_id, target, exact_scopes = EVIDENCE[finding_id]
            allowed = dict(exact_scopes)
            guard = {"layer": "community", "term_id": term_id}
            def exact_match(item):
                src = str(item.get("source_text") or "")
                key = tuple(map(str, item.get("json_path") or []))
                return (
                    item.get("source_path") == ("localize_dict.json" if len(key) == 1 else "text_data_dict.json")
                    and allowed.get(key) == sha256(src.encode("utf-8")).hexdigest()
                    and _guard_matches_item(item, guard, community_terms, locked_terms)
                    and (finding_id != "cf-0d086fecdb53c3ca" or not any(
                        _guard_matches_item(item, {"layer": "locked", "term_id": cid},
                                            community_terms, locked_terms)
                        for cid in ("character.symboli_kris_s", "character.identity.1083")
                    ))
                )
            finding["canonical_resolution"] = (
                {"layer": "community", "term_id": term_id, "target_vi": target}
                if evidence and all(exact_match(item) for item in evidence) else None
            )
            continue
        if finding_id == "cf-b9e21b82a4226ede":
            from hachimi_tl_vi.item_alias_scope import verified_item_alias_spans

            def has_exact_fan_scope(item):
                source = str(item.get("source_text") or "")
                scope = {
                    "source_path": item.get("source_path"),
                    "json_path": item.get("json_path"),
                }
                if tuple(map(str, item.get("json_path") or [])) not in {
                    ("143", str(i)) for i in (14, 15, 16, 17, 18, 22)
                }:
                    return False
                return all(
                    bool(verified_item_alias_spans(source, term_id, **scope))
                    and not _guard_matches_item(
                        item, {"layer": layer, "term_id": term_id}, community_terms, locked_terms
                    )
                    for layer, term_id in (("locked", "stat.power"), ("community", "common.stat.power"))
                )

            if evidence and all(has_exact_fan_scope(item) for item in evidence):
                finding["canonical_resolution"] = {
                    "layer": "context_guard", "term_id": "common.stat.power", "target_vi": "Power",
                }
            else:
                finding["canonical_resolution"] = None
            continue
        if finding_id in {"cf-2411aab42ba1820a", "cf-76bb24521375c568", "cf-aa96f099a1027a81", "cf-ce19b29487f0f44b", "cf-dae17683dc3fd50f"}:
            # Historical alias-level findings incorrectly inherited a Skill title
            # on ordinary adjective/prose: character profile and song metadata.
            # Recheck every actual evidence context; never clear new title evidence.
            legacy = {"layer": "locked", "term_id": "reviewed.skill_name.129dce8a1fe3"}
            skill = {"layer": "community", "term_id": "skill.supreme_be"}
            known_contexts = {("163", "1085"), ("144", "1086"), ("128", "1056")}
            if evidence and all(
                item.get("source_path") == "text_data_dict.json"
                and tuple(map(str, item.get("json_path") or [])) in known_contexts
                and "至高无上" in str(item.get("source_text") or "")
                and not _guard_matches_item(item, legacy, community_terms, locked_terms)
                and not _guard_matches_item(item, skill, community_terms, locked_terms)
                for item in evidence
            ):
                finding["canonical_resolution"] = {"layer": "context_guard", "term_id": legacy["term_id"], "target_vi": "Hãy Là Tối Thượng"}
            else:
                finding["canonical_resolution"] = None
            continue
        if finding_id in {"cf-02b3d25641433cfb", "cf-ad89ae9385ba924e", "cf-d39cfe606d4c854c", "cf-dc9ef1bd0ee0af6d", "cf-fa3b4a8c89c84ce6"}:
            # Prior alias-level resolution confused the character Mejiro Bright
            # and ordinary "bright future" catalog prose with Skill 光明.
            legacy = {"layer": "locked", "term_id": "reviewed.skill_name.6b9641d2417b"}
            character = {"layer": "locked", "term_id": "character.mejiro_bright"}
            known = {("15", "107401"), ("15", "107446"), ("15", "901074"), ("10", "1007401"), ("10", "1007402"), ("10", "10111"), ("10", "10142"), ("113", "107401"), ("113", "107402"), ("113", "107403"), ("163", "1074")}
            def covered_bright(item):
                if item.get("source_path") != "text_data_dict.json" or _guard_matches_item(item, legacy, community_terms, locked_terms):
                    return False
                key = tuple(map(str, item.get("json_path") or []))
                source = str(item.get("source_text") or "")
                if key in known:
                    return "目白光明" in source and _guard_matches_item(item, character, community_terms, locked_terms)
                return key == ("128", "1138") and "光明的未来" in source
            if evidence and all(covered_bright(item) for item in evidence):
                finding["canonical_resolution"] = {"layer": "context_guard", "term_id": legacy["term_id"], "target_vi": "Ánh sáng"}
            else:
                finding["canonical_resolution"] = None
            continue
        if finding_id == "cf-f5747cdfbd135ea9":
            # This historical alias-level finding was incorrectly resolved to the
            # character on source alias alone. The concrete evidence is the race.
            race = {"layer":"community", "term_id":"race.st_lite_kinen.name"}
            character = {"layer":"locked", "term_id":"character.saint_lite"}
            if evidence and all(
                _guard_matches_item(item, race, community_terms, locked_terms)
                and not _guard_matches_item(item, character, community_terms, locked_terms)
                for item in evidence
            ):
                finding["canonical_resolution"] = {
                    "layer":"context_guard", "term_id":race["term_id"], "target_vi":"St. Lite Kinen",
                }
            else:
                finding["canonical_resolution"] = None
            continue
        if isinstance(finding.get("canonical_resolution"), dict):
            continue

        if finding_id == "cf-9c092ac1de779e91":
            # This historical aggregate deliberately mixed the race state with
            # an exact character Condition and a prose profile phrase. Recheck
            # the *actual* evidence contexts rather than closing on alias alone.
            race = {"layer": "community", "term_id": "race_state.rushed.text131"}
            legacy = {"layer": "locked", "term_id": "reviewed.system_label.841121610784"}
            condition = {"layer": "community", "term_id": "condition.epiphaneia.no_holding_back"}
            def covered(item):
                if item.get("source_path") != "text_data_dict.json":
                    return False
                path = list(map(str, item.get("json_path") or []))
                source = str(item.get("source_text") or "")
                community = _guard_matches_item(item, race, community_terms, locked_terms)
                locked = _guard_matches_item(item, legacy, community_terms, locked_terms)
                if path[:1] == ["131"]:
                    return community and locked
                if community or locked:
                    return False
                if path == ["142", "44"] and source == "传至双腿的焦躁":
                    return _guard_matches_item(item, condition, community_terms, locked_terms)
                return path == ["167", "1070"] and source == "有焦躁时就会缩起来的习惯"
            if evidence and all(covered(item) for item in evidence):
                finding["canonical_resolution"] = {
                    "layer": "context_guard", "term_id": race["term_id"], "target_vi": "Rushed",
                }
            continue

        positive_guard = POSITIVE_EVIDENCE_GUARDS.get(finding_id)
        if positive_guard is not None:
            if not evidence:
                continue
            suggested = {
                str(value).strip().casefold()
                for value in finding.get("suggested_targets_vi", [])
                if str(value).strip()
            }
            expected = str(positive_guard["target_vi"]).strip().casefold()
            if suggested and expected not in suggested:
                continue
            if not all(
                _guard_matches_item(item, positive_guard, community_terms, locked_terms)
                for item in evidence
            ):
                continue
            if finding_id == "cf-a7be9f83900b3af8" and any(
                _guard_matches_item(
                    item, {"layer": "locked", "term_id": "reviewed.system_label.79ccba4482c3"},
                    community_terms, locked_terms,
                )
                for item in evidence
            ):
                continue
            finding["canonical_resolution"] = {
                "layer": str(positive_guard["layer"]),
                "term_id": str(positive_guard["term_id"]),
                "target_vi": str(positive_guard["target_vi"]),
            }
            continue

        guard = GUARDS.get(finding_id)
        if guard is None:
            continue
        # Context guards are fallback evidence that an old overmatching rule has
        # been neutralized. Never replace a positive canonical resolution that
        # already matches the reviewed target; canonical refresh owns that result.
        if not evidence:
            continue
        still_overmatches = any(
            _guard_matches_item(item, guard, community_terms, locked_terms)
            for item in evidence
        )
        if still_overmatches:
            continue
        finding["canonical_resolution"] = {
            "layer": "context_guard",
            "term_id": str(guard["term_id"]),
            "target_vi": str(guard["target_vi"]),
        }

    changed = before != json.dumps(payload, ensure_ascii=False, sort_keys=True)
    if changed and ledger is None:
        _write(path, payload)
    return changed


def main() -> int:
    changed = resolve(ROOT)
    print(f"context_guard_resolutions_changed={str(changed).lower()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
