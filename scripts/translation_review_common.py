from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any

from hachimi_tl_vi.term_alias_mask import mask_alias_occurrences
from hachimi_tl_vi.dialogue_stat_scope import explicit_dialogue_stat_aliases, item_term_policy_view
from hachimi_tl_vi.numeric_unit_identity import (
    existing_lucky_seven_spark_numeric_view,
    is_verified_unit_scope,
    numeric_token_counts,
    verified_unit_equivalence,
)

try:
    from scripts.canonical_findings import active_findings, finding_matches_item, finding_semantic_view
except ModuleNotFoundError:
    from canonical_findings import active_findings, finding_matches_item, finding_semantic_view  # type: ignore[no-redef]

# Letters/ideographs only; do not classify JP punctuation such as U+30FB middle dot as leakage.
_CJK_RE = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u3400-\u4dbf\u4e00-\u9fff]")

# Only files that deterministically define the normal review policy belong in the
# global plan snapshot. Character/speech evidence is intentionally lazy and
# targeted per item; changing one profile must not invalidate 19k unrelated
# system/UI/skill review decisions.
#
# Source-bridge files are deliberately NOT included here. They are versioned by
# source_bridge_policy_hash() and applied item-by-item so a new bridge safeguard
# reopens only entries that actually match it instead of invalidating all 19k.
CONTEXT_PATHS = (
    "GAME_CONTEXT.md",
    "glossary/translation_audit_policy.json",
    "glossary/skill_name_style.json",
    "glossary/style_rules.json",
)
SOURCE_BRIDGE_PATH = "glossary/source_bridge_terms.json"
SOURCE_BRIDGE_GENERATED_PATH = "glossary/source_bridge_risks.generated.json"
SOURCE_BRIDGE_PATHS = (SOURCE_BRIDGE_PATH, SOURCE_BRIDGE_GENERATED_PATH)
CANONICAL_FINDINGS_PATH = "glossary/canonical_findings.json"
RECHECK_REQUESTS_PATH = "glossary/translation_recheck_requests.json"



def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def text_fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _global_context_bytes(rel: str, path: Path) -> bytes:
    if rel not in {"glossary/term_registry.json", "glossary/ui_community_terms.json"}:
        # Text context is committed with LF. Windows working-tree CRLF must
        # not invalidate otherwise identical repository-owned review policy.
        return path.read_bytes().replace(b"\r\n", b"\n")
    payload = load_json(path, {}) or {}
    if not isinstance(payload, dict):
        return path.read_bytes()
    semantic = dict(payload)
    semantic["terms"] = [
        term for term in payload.get("terms", [])
        if isinstance(term, dict) and str(term.get("invalidation_scope", "global")) != "item"
    ]
    return json.dumps(semantic, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def context_snapshot_hash(repo_root: Path) -> str:
    """Hash global review policy while excluding explicitly item-scoped canon records."""
    digest = hashlib.sha256()
    for rel in CONTEXT_PATHS:
        digest.update(rel.encode("utf-8") + b"\0")
        path = repo_root / rel
        if path.exists():
            digest.update(_global_context_bytes(rel, path))
        digest.update(b"\0")
    return digest.hexdigest()


def load_recheck_requests(repo_root: Path) -> list[dict[str, Any]]:
    """Stable, exact identity scopes that require one fresh review decision.

    Existing reviewed history is never deleted or directly rewritten. Requests
    become part of the matching item's context; a subsequent accepted decision
    stores that context and is resolved normally. A missing file means no
    targeted rechecks, preserving all earlier policy hashes.
    """
    payload = load_json(repo_root / RECHECK_REQUESTS_PATH, None)
    if payload is None:
        return []
    if not isinstance(payload, dict) or payload.get("schema_version") != 1 or not isinstance(payload.get("requests"), list):
        raise ValueError("invalid translation recheck request registry")
    out = []
    ids = set()
    for row in payload["requests"]:
        if not isinstance(row, dict):
            raise ValueError("invalid translation recheck request")
        rid, uid = row.get("request_id"), row.get("uid")
        source_path, json_path = row.get("source_path"), row.get("json_path")
        fingerprint, version = row.get("source_fingerprint"), row.get("scope_version")
        prior = row.get("prior_current_fingerprint")
        if (not isinstance(rid, str) or not rid.strip() or rid in ids or
            not isinstance(uid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+:[0-9a-f]{24}", uid) or
            not isinstance(source_path, str) or not source_path or source_path.startswith("/") or
            chr(92) in source_path or ":" in source_path or ".." in source_path.split("/") or
            not isinstance(json_path, list) or not json_path or not all(isinstance(v, str) for v in json_path) or
            not isinstance(fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", fingerprint) or
            not isinstance(prior, str) or not re.fullmatch(r"[0-9a-f]{64}", prior) or
            not isinstance(version, str) or not version.strip() or
            not isinstance(row.get("reason"), str) or not row["reason"].strip()):
            raise ValueError("invalid/duplicate exact translation recheck scope")
        ids.add(rid)
        # Historical current fingerprint/reason are evidence, not an
        # enforcement effect. Keeping version/source identity stable avoids
        # reopening repaired targets after their accepted fresh decision.
        out.append({"id":rid,"uid":uid,"source_path":source_path,
                    "json_path":json_path,"source_fingerprint":fingerprint,
                    "scope_version":version})
    return sorted(out, key=lambda row: row["id"])


def item_scoped_policy_hash(repo_root: Path) -> str:
    """Hash terminology policy that can reopen only matching review items.

    Canonical findings are intentionally excluded from plan identity: the merger
    applies active findings dynamically item-by-item. Evidence growth or a newly
    reported finding therefore cannot churn the entire active plan.
    """
    semantic: dict[str, list[dict[str, Any]]] = {}
    for rel in ("glossary/term_registry.json", "glossary/ui_community_terms.json"):
        payload = load_json(repo_root / rel, {}) or {}
        terms = payload.get("terms", []) if isinstance(payload, dict) else []
        semantic[rel] = sorted(
            [term for term in terms if isinstance(term, dict)],
            key=lambda term: str(term.get("id", "")),
        )
    requests = load_recheck_requests(repo_root)
    if requests:
        semantic[RECHECK_REQUESTS_PATH] = requests
    encoded = json.dumps(semantic, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def source_bridge_policy_hash(repo_root: Path) -> str:
    """Hash only effective bridge enforcement, not generated audit bookkeeping.

    The generated registry's summary/evidence can grow when curation workers add
    duplicate or unrelated notes. Those changes should not invalidate active
    review plans. A hash change is reserved for an actual manual rule change or
    for adding/removing/changing an automatically enforced untrusted source.
    """
    manual = load_json(repo_root / SOURCE_BRIDGE_PATH, {}) or {}
    generated = load_json(repo_root / SOURCE_BRIDGE_GENERATED_PATH, {}) or {}
    if not isinstance(manual, dict):
        manual = {}
    if not isinstance(generated, dict):
        generated = {}

    generated_untrusted: list[dict[str, Any]] = []
    for risk in generated.get("untrusted_sources", []):
        if not isinstance(risk, dict):
            continue
        aliases = sorted(str(value).strip() for value in risk.get("zh_cn_exact", []) if str(value).strip())
        if not aliases:
            continue
        generated_untrusted.append({
            "id": str(risk.get("id", "")),
            "zh_cn_exact": aliases,
            "mode": str(risk.get("mode", "defer_until_canonical")),
        })
    generated_untrusted.sort(key=lambda item: (tuple(item["zh_cn_exact"]), item["id"], item["mode"]))

    semantic = {
        "manual_terms": [item for item in manual.get("terms", []) if isinstance(item, dict)],
        "manual_untrusted_sources": [
            item for item in manual.get("untrusted_sources", []) if isinstance(item, dict)
        ],
        "generated_untrusted_sources": generated_untrusted,
    }
    encoded = json.dumps(
        semantic,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def get_json_path(document: Any, path: list[Any]) -> Any:
    node = document
    for segment in path:
        if isinstance(node, dict):
            node = node[str(segment)]
        elif isinstance(node, list):
            if not isinstance(segment, int):
                raise TypeError(f"list path segment must be int, got {segment!r}")
            node = node[segment]
        else:
            raise TypeError(f"cannot traverse through {type(node).__name__}")
    return node


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def contains_any(text: str, values: list[str]) -> bool:
    normalized = normalize(text)
    return any(normalize(value) in normalized for value in values if value)


def _alias_matches(source: str, alias: str, mode: str = "contains") -> bool:
    if not alias:
        return False
    if mode == "exact":
        return source.strip() == alias.strip()
    if source == alias:
        return True
    return len(alias) >= 2 and alias in source


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    return []


def _context_matches(
    term: dict[str, Any],
    *,
    key: str | None,
    source_path: str | None,
    json_path: list[Any] | None,
) -> bool:
    source_paths = _strings(term.get("source_paths"))
    if source_paths and (source_path is None or source_path not in source_paths):
        return False
    exact_keys = _strings(term.get("key_exact"))
    if exact_keys and (key is None or key not in exact_keys):
        return False
    prefixes = _strings(term.get("key_prefixes"))
    if prefixes and (key is None or not any(key.startswith(prefix) for prefix in prefixes)):
        return False
    raw_prefixes = term.get("json_path_prefixes", [])
    if raw_prefixes:
        if not isinstance(json_path, list):
            return False
        normalized_path = [str(value) for value in json_path]
        matched_prefix = False
        for raw in raw_prefixes:
            values = raw if isinstance(raw, list) else [raw]
            prefix = [str(value) for value in values]
            if normalized_path[: len(prefix)] == prefix:
                matched_prefix = True
                break
        if not matched_prefix:
            return False
    return True


def _matched_aliases(
    source: str, aliases: list[str], term: dict[str, Any],
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> list[str]:
    qualified = explicit_dialogue_stat_aliases(source, aliases, term, source_path)
    if qualified is not None:
        return qualified
    mode = str(term.get("match_mode", "contains"))
    mask = mask_alias_occurrences(source, term, source_path=source_path, json_path=json_path)
    return [alias for alias in aliases if _alias_matches(mask, alias, mode)]


def _source_is_excluded(source: str, term: dict[str, Any]) -> bool:
    stripped = source.strip()
    exact = [str(value) for value in term.get("exclude_source_exact", []) if str(value)]
    if any(stripped == value.strip() for value in exact):
        return True
    contains = [str(value) for value in term.get("exclude_source_contains", []) if str(value)]
    return any(value in source for value in contains)


def item_scoped_context_hash(
    *,
    key: str | None,
    source: str,
    source_path: str | None,
    json_path: list[Any] | None,
    locked_terms: list[dict[str, Any]],
    community_terms: list[dict[str, Any]],
    canonical_findings: list[dict[str, Any]] | None = None,
    uid: str | None = None,
    recheck_requests: list[dict[str, Any]] | None = None,
) -> str | None:
    matched: list[dict[str, Any]] = []
    for layer, terms, alias_field in (
        ("locked", locked_terms, "zh_cn"),
        ("community", community_terms, "source_aliases"),
    ):
        for term in terms:
            if _source_is_excluded(source, term):
                continue
            if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
                continue
            aliases = _strings(term.get(alias_field))
            if not _matched_aliases(source, aliases, term, source_path, json_path):
                continue
            matched.append({"layer": layer, "term": item_term_policy_view(term, source_path)})
    for finding in canonical_findings or []:
        matched.append({"layer": "canonical_finding", "term": finding_semantic_view(finding)})
    for request in recheck_requests or []:
        if (request["uid"] == uid and request["source_path"] == source_path and
            request["json_path"] == [str(v) for v in json_path or []] and
            request["source_fingerprint"] == text_fingerprint(source)):
            matched.append({"layer":"translation_recheck","term":request})
    if not matched:
        return None
    matched.sort(key=lambda item: (item["layer"], str(item["term"].get("id", ""))))
    encoded = json.dumps(matched, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_locked_terms(repo_root: Path) -> list[dict[str, Any]]:
    payload = load_json(repo_root / "glossary/term_registry.json", {"terms": []})
    return [
        term for term in payload.get("terms", [])
        if isinstance(term, dict) and bool(term.get("locked")) and str(term.get("target_vi", "")).strip()
    ]


def locked_term_matches(
    source: str,
    target: str,
    terms: list[dict[str, Any]],
    *,
    key: str | None = None,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for term in terms:
        if _source_is_excluded(source, term):
            continue
        if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
            continue
        aliases = [str(v) for v in term.get("zh_cn", []) if str(v)]
        matched_aliases = _matched_aliases(source, aliases, term, source_path, json_path)
        if not matched_aliases:
            continue
        expected = str(term["target_vi"])
        result.append({
            "id": str(term.get("id", "")),
            "target_vi": expected,
            "matched_aliases": matched_aliases,
            "present": contains_any(target, [expected]),
        })
    return result


def load_community_terms(repo_root: Path) -> list[dict[str, Any]]:
    payload = load_json(repo_root / "glossary/ui_community_terms.json", {"terms": []})
    return [term for term in payload.get("terms", []) if isinstance(term, dict)]


def community_term_matches(
    key: str | None,
    source: str,
    target: str,
    terms: list[dict[str, Any]],
    *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for term in terms:
        if _source_is_excluded(source, term):
            continue
        if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
            continue
        aliases = [str(v) for v in term.get("source_aliases", []) if str(v)]
        matched_aliases = _matched_aliases(source, aliases, term, source_path, json_path)
        if not matched_aliases:
            continue
        accepted = list(dict.fromkeys(
            [str(v) for v in term.get("accepted", []) if str(v)]
            + [str(v) for v in term.get("compact", []) if str(v)]
        ))
        forbidden = [str(v) for v in term.get("forbidden", []) if str(v)]
        result.append({
            "id": str(term.get("id", "")),
            "preferred": str(term.get("preferred", "")),
            "accepted": accepted,
            "forbidden": forbidden,
            "matched_aliases": matched_aliases,
            "accepted_present": contains_any(target, accepted),
            "forbidden_present": contains_any(target, forbidden),
            "require_accepted": bool(term.get("require_accepted", True)),
            "basis": str(term.get("basis", "")),
        })
    return result


def load_canonical_findings(repo_root: Path) -> list[dict[str, Any]]:
    payload = load_json(repo_root / CANONICAL_FINDINGS_PATH, {"findings": []}) or {}
    return active_findings(payload if isinstance(payload, dict) else {})


def canonical_finding_matches(
    key: str | None,
    source: str,
    findings: list[dict[str, Any]],
    *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for finding in findings:
        if finding_matches_item(
            finding, key=key, source=source, source_path=source_path, json_path=json_path
        ):
            result.append(finding_semantic_view(finding))
    return result

def batch_item_context_matches(repo_root: Path, batch: dict[str, Any]) -> set[str] | None:
    """Return exact unchanged item UIDs, or None for missing/malformed evidence.

    A changed item is not evidence against other items. This proof is only
    valid after the caller checks the global context and policy version.
    Dynamic validation and exact current target checks are still required.
    """
    items = batch.get("items")
    if not isinstance(items, list) or not items:
        return None
    locked = load_locked_terms(repo_root)
    community = load_community_terms(repo_root)
    findings = load_canonical_findings(repo_root)
    requests = load_recheck_requests(repo_root)
    unchanged: set[str] = set()
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict) or "item_context_sha256" not in item:
            return None
        uid = item.get("uid")
        if not isinstance(uid, str) or not uid.strip() or uid in seen:
            return None
        seen.add(uid)
        source = item.get("source_text")
        if not isinstance(source, str) or text_fingerprint(source) != item.get("source_fingerprint"):
            return None
        current = item.get("current_text")
        if not isinstance(current, str) or text_fingerprint(current) != item.get("current_fingerprint"):
            return None
        key, source_path, json_path = item.get("key"), item.get("source_path"), item.get("json_path")
        if not isinstance(source_path, str) or not isinstance(json_path, list):
            return None
        matching_findings = canonical_finding_matches(
            key, source, findings, source_path=source_path, json_path=json_path
        )
        current_hash = item_scoped_context_hash(
            key=key, source=source, source_path=source_path, json_path=json_path,
            locked_terms=locked, community_terms=community, canonical_findings=matching_findings,
            uid=uid, recheck_requests=requests,
        )
        if current_hash == item["item_context_sha256"]:
            unchanged.add(uid)
    return unchanged


def batch_item_contexts_unchanged(repo_root: Path, batch: dict[str, Any]) -> bool:
    """Compatibility proof: require every item's context to remain unchanged."""
    matches = batch_item_context_matches(repo_root, batch)
    return matches is not None and len(matches) == len(batch["items"])


def load_source_bridge_config(repo_root: Path) -> dict[str, Any]:
    manual = load_json(repo_root / SOURCE_BRIDGE_PATH, {"terms": [], "untrusted_sources": []})
    generated = load_json(repo_root / SOURCE_BRIDGE_GENERATED_PATH, {"untrusted_sources": []})
    if not isinstance(manual, dict):
        manual = {"terms": [], "untrusted_sources": []}
    if not isinstance(generated, dict):
        generated = {"untrusted_sources": []}

    untrusted: list[dict[str, Any]] = []
    seen_alias_sets: set[tuple[str, ...]] = set()
    for payload in (manual, generated):
        for risk in payload.get("untrusted_sources", []):
            if not isinstance(risk, dict):
                continue
            aliases = tuple(sorted(str(v).strip() for v in risk.get("zh_cn_exact", []) if str(v).strip()))
            if not aliases or aliases in seen_alias_sets:
                continue
            seen_alias_sets.add(aliases)
            untrusted.append(risk)

    return {
        "schema_version": manual.get("schema_version", 1),
        "policy": manual.get("policy", {}),
        "terms": [item for item in manual.get("terms", []) if isinstance(item, dict)],
        "untrusted_sources": untrusted,
        "generated_summary": generated.get("summary", {}),
    }


def source_bridge_term_matches(
    source: str,
    target: str,
    terms: list[dict[str, Any]],
    *,
    key: str | None = None,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for term in terms:
        if not isinstance(term, dict):
            continue
        if _source_is_excluded(source, term):
            continue
        if not _context_matches(term, key=key, source_path=source_path, json_path=json_path):
            continue
        aliases = [str(v) for v in term.get("zh_cn", []) if str(v)]
        matched_aliases = _matched_aliases(source, aliases, term, source_path, json_path)
        if not matched_aliases:
            continue
        accepted = [str(v) for v in term.get("accepted", []) if str(v)]
        forbidden = [str(v) for v in term.get("forbidden", []) if str(v)]
        result.append({
            "id": str(term.get("id", "")),
            "preferred": str(term.get("preferred", "")),
            "accepted": accepted,
            "forbidden": forbidden,
            "matched_aliases": matched_aliases,
            "accepted_present": contains_any(target, accepted),
            "forbidden_present": contains_any(target, forbidden),
            "require_accepted": bool(term.get("require_accepted", True)),
            "ja": [str(v) for v in term.get("ja", []) if str(v)],
            "note": str(term.get("note", "")),
        })
    return result


def source_bridge_risk_matches(source: str, risks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    stripped = source.strip()
    result: list[dict[str, Any]] = []
    for risk in risks:
        if not isinstance(risk, dict):
            continue
        aliases = [str(v).strip() for v in risk.get("zh_cn_exact", []) if str(v).strip()]
        matched_aliases = [alias for alias in aliases if stripped == alias]
        if not matched_aliases:
            continue
        result.append({
            "id": str(risk.get("id", "")),
            "matched_aliases": matched_aliases,
            "ja": [str(v) for v in risk.get("ja", []) if str(v)],
            "mode": str(risk.get("mode", "defer_until_canonical")),
            "note": str(risk.get("note", "")),
            "evidence": [item for item in risk.get("evidence", []) if isinstance(item, dict)],
        })
    return result


def suppress_overridden_locked_terms(
    locked_terms: list[dict[str, Any]],
    community_terms: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Apply documented precedence: player-facing community terms override older locked mappings.

    We only suppress a locked match when both layers matched at least one identical source alias,
    so unrelated concepts appearing in the same sentence remain independently enforced.
    """
    community_aliases = {
        str(alias)
        for term in community_terms
        for alias in term.get("matched_aliases", [])
        if str(alias)
    }
    if not community_aliases:
        return locked_terms
    return [
        term for term in locked_terms
        if community_aliases.isdisjoint({str(alias) for alias in term.get("matched_aliases", []) if str(alias)})
    ]


def load_skill_examples(repo_root: Path) -> dict[str, dict[str, Any]]:
    payload = load_json(repo_root / "glossary/skill_name_style.json", {"canonical_examples": []})
    result: dict[str, dict[str, Any]] = {}
    for item in payload.get("canonical_examples", []):
        if not isinstance(item, dict):
            continue
        source = str(item.get("source_zh_cn", "")).strip()
        target = str(item.get("target_vi", "")).strip()
        if source and target:
            result[source] = {
                "source_zh_cn": source,
                "target_vi": target,
                "ja": item.get("ja", []),
                "note": str(item.get("note", "")),
            }
    return result


def semantic_guard_flags(
    source: str, target: str, *,
    source_path: str | None = None, json_path: list[Any] | None = None,
) -> list[str]:
    """Conservative semantic tripwires that only prioritize review; they never auto-rewrite text."""
    flags: list[str] = []
    source_numbers = numeric_token_counts(source)
    numeric_view = existing_lucky_seven_spark_numeric_view(
        source, target, source_path=source_path, json_path=json_path,
    )
    target_numbers = numeric_token_counts(numeric_view)
    unit_scope = is_verified_unit_scope(
        source, source_path=source_path, json_path=json_path,
    )
    numeric_matches = verified_unit_equivalence(
        source, target, source_path=source_path, json_path=json_path,
    ) if unit_scope else source_numbers == target_numbers
    if not numeric_matches:
        flags.append("numeric_token_mismatch")

    normalized_target = normalize(target)
    semantic_pairs = (
        (("不能", "无法", "不可", "不可以"), ("không thể", "không được"), "negation_capability_risk"),
        (("还未", "尚未", "未"), ("chưa",), "not_yet_risk"),
        (("没有", "无"), ("không có", "không còn"), "absence_risk"),
        (("以上",), ("trở lên", "ít nhất", "từ"), "lower_bound_risk"),
        (("以下",), ("trở xuống", "không quá", "tối đa"), "upper_bound_risk"),
        (("以内",), ("trong vòng", "không quá", "tối đa"), "within_limit_risk"),
        (("超过",), ("vượt", "hơn"), "exceeds_risk"),
        (("增加", "提升", "提高"), ("tăng",), "increase_direction_risk"),
        (("减少", "降低", "下降"), ("giảm",), "decrease_direction_risk"),
    )
    for source_markers, target_markers, flag in semantic_pairs:
        if any(marker in source for marker in source_markers) and not any(marker in normalized_target for marker in target_markers):
            flags.append(flag)
    return flags


def risk_metadata(
    source: str,
    target: str,
    locked_terms: list[dict[str, Any]],
    community_terms: list[dict[str, Any]],
    skill_example: dict[str, Any] | None,
    source_bridge_terms: list[dict[str, Any]] | None = None,
    source_bridge_risks: list[dict[str, Any]] | None = None,
    *,
    source_path: str | None = None,
    json_path: list[Any] | None = None,
) -> tuple[list[str], int]:
    flags: list[str] = []
    score = 0
    if source.strip() == target.strip():
        flags.append("source_equal_target")
        score += 10
    if _CJK_RE.search(target):
        flags.append("cjk_in_target")
        score += 8
    if source.strip() and target.strip():
        ratio = len(target) / max(1, len(source))
        if ratio > 3.0:
            flags.append("very_long_target")
            score += 3
        elif ratio < 0.25:
            flags.append("very_short_target")
            score += 3
    if any(not item["present"] for item in locked_terms):
        flags.append("locked_term_mismatch")
        score += 8
    if community_terms:
        flags.append("community_term")
        score += 2
    if any(item["forbidden_present"] for item in community_terms):
        flags.append("community_calque_risk")
        score += 8
    if any(item["require_accepted"] and item["accepted"] and not item["accepted_present"] for item in community_terms):
        flags.append("community_term_mismatch")
        score += 6
    if skill_example is not None and normalize(target) != normalize(str(skill_example["target_vi"])):
        flags.append("canonical_skill_name_mismatch")
        score += 10

    bridge_terms = source_bridge_terms or []
    bridge_risks = source_bridge_risks or []
    if bridge_terms:
        flags.append("source_bridge_term")
        score += 3
    if any(item.get("forbidden_present") for item in bridge_terms):
        flags.append("source_bridge_calque_risk")
        score += 12
    if any(item.get("require_accepted", True) and item.get("accepted") and not item.get("accepted_present") for item in bridge_terms):
        flags.append("source_bridge_term_mismatch")
        score += 10
    if bridge_risks:
        flags.append("source_bridge_untrusted")
        score += 14

    semantic_flags = semantic_guard_flags(source, target, source_path=source_path, json_path=json_path)
    flags.extend(flag for flag in semantic_flags if flag not in flags)
    score += 5 * len(semantic_flags)
    return flags, score
