from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.build_progress_dashboard_v3 import translation_review
from scripts.build_translation_regression_memory import build
from scripts.merge_translation_review import merge
from scripts.translation_review_common import (
    context_snapshot_hash, item_scoped_policy_hash, source_bridge_policy_hash, text_fingerprint,
)

ROOT = Path(__file__).resolve().parents[1]


def write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8", newline="\n")


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fixture(root: Path, *, unrelated=False, placeholder=False):
    source_commit = "a" * 40
    sources = ["\u732b{0}" if placeholder else "\u732b", "\u72d7", "\u9e1f"]
    currents = ["Meo cu {0}" if placeholder else "Meo cu", "Cho cu", "Chim cu"]
    targets = ["Meo", "Cho", "Chim"]
    keys = ["Cat", "Dog", "Bird"]
    uids = [f"zhcn:{key.lower()}" for key in keys]
    source_entries = [
        {"uid": uid, "kind": "localize", "source_path": "localize_dict.json",
         "json_path": [key], "source_text": source, "source_fingerprint": text_fingerprint(source)}
        for key, uid, source in zip(keys, uids, sources)
    ]
    # A real immutable local Git source queue; no remote or mock source proof.
    subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
    source_file = root / "work/source_batches/batch-00001.json"
    write(source_file, {"batch": 1, "source_commit": source_commit, "entries": source_entries})
    subprocess.run(["git", "-C", str(root), "add", "work/source_batches/batch-00001.json"], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    "commit", "-qm", "Pinned source"], check=True)
    source_pin = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    write(root / "work/merged/batch-00001.json", {
        "batch": 1, "source_commit": source_commit, "source_batch_ref": source_pin, "status": "merged",
        "entry_count": len(sources),
    })
    policy_hash, context_hash, bridge_hash = (
        item_scoped_policy_hash(root), context_snapshot_hash(root), source_bridge_policy_hash(root)
    )
    plan_id, batch_id, claim_id = "p3-partial", "p3-partial-b0001", "c1"
    items = [
        {**entry, "source_batch": 1, "entry_index": i, "key": key, "current_text": current,
         "current_fingerprint": text_fingerprint(current), "item_context_sha256": None,
         "locked_terms": [], "community_terms": [], "source_bridge_terms": [], "source_bridge_risks": []}
        for i, (entry, key, current) in enumerate(zip(source_entries, keys, currents))
    ]
    batch_rel = f"work/translation_review/batches/{plan_id}/{batch_id}.json"
    batch_path = root / batch_rel
    write(batch_path, {"plan_id": plan_id, "batch_id": batch_id, "items": items})
    plan_rel = f"work/translation_review/plans/{plan_id}.json"
    plan = {
        "plan_id": plan_id, "policy_version": 3, "context_snapshot_sha256": context_hash,
        "item_scoped_policy_sha256": policy_hash, "source_bridge_policy_sha256": bridge_hash,
        "candidate_count": len(items), "batch_count": 1,
        "batches": [{"batch_id": batch_id, "batch_path": batch_rel}],
    }
    write(root / plan_rel, plan)
    write(root / "work/translation_review/active_plan.json", {**plan, "plan_path": plan_rel, "status": "active"})
    write(root / "work/parallel_state.json", {"translation_review_gate": {"enabled": True, "review_scope_entries": len(items), "policy_version": 3, "claims_allowed": True}})
    local = root / "localized_data/localize_dict.json"
    write(local, dict(zip(keys, currents)))
    metadata = {"plan_id": plan_id, "batch_id": batch_id, "claim_id": claim_id, "worker_id": "owner"}
    result_rel = f"work/translation_review/results/{batch_id}/{claim_id}.json"
    result_path = root / result_rel
    write(result_path, {**metadata, "status": "complete", "completed_count": len(items),
                        "decisions": [{"uid": i["uid"], "current_fingerprint": i["current_fingerprint"],
                                       "action": "revise", "confidence": "high", "reason": "Natural label.",
                                       "proposed_text": t} for i, t in zip(items, targets)]})
    completion_path = root / "work/translation_review/completions" / batch_id / f"{claim_id}.json"
    write(completion_path, {**metadata, "result_path": result_rel, "completed_at": "2026-12-27T01:02:00Z"})
    claim_path = root / "work/translation_review/claims" / f"{batch_id}.json"
    write(claim_path, {**metadata, "status": "complete", "partial_result_path": result_rel,
                       "claimed_at": "2026-12-27T01:00:00Z", "expires_at": "2026-12-27T01:06:00Z"})
    write(root / "glossary/ui_community_terms.json", {"terms": [{
        "id": "new.term", "source_aliases": ["\u9c7c" if unrelated else sources[1]],
        "preferred": "Cun", "accepted": ["Cun"], "match_mode": "exact", "invalidation_scope": "item",
    }]})
    assert item_scoped_policy_hash(root) != policy_hash
    return {"batch": batch_path, "result": result_path, "completion": completion_path, "claim": claim_path,
            "local": local, "marker": root / "work/translation_review/merged" / f"{batch_id}.json",
            "index": root / "work/translation_review/reviewed_index.json", "original": dict(zip(keys, currents))}


def test_partial_actual_entrypoint_counts_only_applied_subset(tmp_path):
    f = fixture(tmp_path)
    original_result, original_completion = f["result"].read_bytes(), f["completion"].read_bytes()
    process = subprocess.run([sys.executable, str(ROOT / "scripts/merge_translation_review.py"),
                              "--repo-root", str(tmp_path)], cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")
    report = json.loads(process.stdout)
    assert report["counts"] == {"revise": 2, "keep": 0, "defer": 0}
    assert read(f["local"]) == {"Cat": "Meo", "Dog": "Cho cu", "Bird": "Chim"}
    marker = read(f["marker"])
    assert marker["partial_merge"] is True
    assert marker["admitted_uids"] == ["zhcn:bird", "zhcn:cat"]
    assert marker["admitted_revision_uids"] == ["zhcn:bird", "zhcn:cat"]
    assert marker["skipped_uids"] == [{"uid": "zhcn:dog", "reason": "item_scoped_context_changed"}]
    assert set(read(f["index"])["entries"]) == {"zhcn:bird", "zhcn:cat"}
    assert f["result"].read_bytes() == original_result and f["completion"].read_bytes() == original_completion
    memory = build(tmp_path)
    assert {row["uid"] for row in memory["entries"]} == {"zhcn:bird", "zhcn:cat"}
    progress = translation_review(tmp_path, datetime.now(timezone.utc), 3)
    assert progress["resolved_entries"] == 2 and progress["unresolved_entries"] == 1
    assert progress["partial_merged_batches"] == 1 and progress["partial_skipped_items"] == 1
    assert progress["reviewed_items_current_plan"] == 2 and progress["invalid_partial_markers"] == 0


def test_partial_current_target_changed_skipped_not_written(tmp_path):
    f = fixture(tmp_path)
    current = read(f["local"]); current["Cat"] = "Existing newer target"; write(f["local"], current)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 1
    assert read(f["local"])["Cat"] == "Existing newer target"
    assert set(read(f["index"])["entries"]) == {"zhcn:bird"}
    assert {x["reason"] for x in read(f["marker"])["skipped_uids"]} == {"item_scoped_context_changed", "current_fingerprint_changed"}


def test_partial_global_context_mismatch_never_carries(tmp_path):
    f = fixture(tmp_path)
    (tmp_path / "GAME_CONTEXT.md").write_text("Different global policy", encoding="utf-8")
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 0
    assert report["superseded_batches"][0]["reason"] == "review_context_changed"
    assert read(f["local"]) == f["original"]


def test_partial_tampered_assigned_uid_cannot_pass_pin(tmp_path):
    f = fixture(tmp_path)
    batch = read(f["batch"]); batch["items"][0]["uid"] = "zhcn:forged"; write(f["batch"], batch)
    result = read(f["result"]); result["decisions"][0]["uid"] = "zhcn:forged"; write(f["result"], result)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 0
    assert read(f["local"]) == f["original"]


@pytest.mark.parametrize("case", ["malformed_string", "unassigned_uid", "duplicate_uid", "partial_result", "wrong_owner", "wrong_fingerprint", "nonobject", "missing_claim", "late_marker"])
def test_partial_malformed_or_unowned_result_fail_closed(tmp_path, case):
    f = fixture(tmp_path)
    result = read(f["result"])
    if case == "malformed_string":
        result["decisions"][1]["canonical_finding"] = "cf-not-an-object"  # skipped row still must validate schema
    elif case == "unassigned_uid":
        result["decisions"][1]["uid"] = "zhcn:forged"
    elif case == "duplicate_uid":
        result["decisions"][1]["uid"] = result["decisions"][0]["uid"]
    elif case == "partial_result":
        result["status"] = "partial"
    elif case == "wrong_owner":
        result["worker_id"] = "other"
    elif case == "wrong_fingerprint":
        result["decisions"][1]["current_fingerprint"] = "bad"
    elif case == "nonobject":
        result["decisions"][1] = "bad"
    elif case == "missing_claim":
        f["claim"].unlink()
    elif case == "late_marker":
        completion = read(f["completion"]); completion["completed_at"] = "2026-12-27T01:07:00Z"; write(f["completion"], completion)
    write(f["result"], result)
    original_result, original_completion = f["result"].read_bytes(), f["completion"].read_bytes()
    if case in {"partial_result", "missing_claim", "late_marker"}:
        # Incomplete/foreign/expired ownership is still a hard failure.
        with pytest.raises(ValueError):
            merge(tmp_path)
    else:
        report = merge(tmp_path)
        assert report["counts"] == {"revise": 0, "keep": 0, "defer": 0}
        assert len(report["held_invalid_batches"]) == 1
        assert report["held_invalid_batches"][0]["errors"]
        assert not report["merged_batches"] and not report["revalidated_item_policy_batches"]
        assert read(f["index"])["entries"] == {}
    assert read(f["local"]) == f["original"]
    assert not f["marker"].exists()
    assert f["result"].read_bytes() == original_result and f["completion"].read_bytes() == original_completion


def test_partial_changed_bridge_evidence_excluded(tmp_path):
    f = fixture(tmp_path)
    write(tmp_path / "glossary/source_bridge_terms.json", {"terms": [{
        "id": "new.bridge", "zh_cn": ["\u732b"], "accepted": ["Meo"], "forbidden": ["bad"], "match_mode": "exact",
    }], "untrusted_sources": []})
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 1
    assert read(f["local"]) == {"Cat": "Meo cu", "Dog": "Cho cu", "Bird": "Chim"}
    assert {x["reason"] for x in read(f["marker"])["skipped_uids"]} == {"item_scoped_context_changed", "source_bridge_context_changed"}


def test_partial_dynamic_structural_guard_still_defers(tmp_path):
    f = fixture(tmp_path, placeholder=True)
    report = merge(tmp_path)
    assert report["counts"] == {"revise": 1, "keep": 0, "defer": 1}
    assert read(f["local"])["Cat"] == "Meo cu {0}"
    marker = read(f["marker"])
    assert marker["admitted_revision_uids"] == ["zhcn:bird"]
    assert {row["uid"] for row in build(tmp_path)["entries"]} == {"zhcn:bird"}


def test_partial_regression_and_dashboard_reject_invalid_marker_or_result(tmp_path):
    f = fixture(tmp_path)
    merge(tmp_path)
    original = read(f["marker"])
    tampered = dict(original); tampered["admitted_uids"] = ["zhcn:cat", "zhcn:dog"]; write(f["marker"], tampered)
    assert build(tmp_path)["entries"] == []
    p = translation_review(tmp_path, datetime.now(timezone.utc), 3)
    assert p["invalid_partial_markers"] == 1 and p["resolved_entries"] == 0
    write(f["marker"], original)
    result = read(f["result"]); result["decisions"][0]["proposed_text"] = "Tampered"; write(f["result"], result)
    assert build(tmp_path)["entries"] == []
    p = translation_review(tmp_path, datetime.now(timezone.utc), 3)
    assert p["invalid_partial_markers"] == 1 and p["resolved_entries"] == 0


def test_full_unchanged_item_policy_retains_legacy_behavior(tmp_path):
    f = fixture(tmp_path, unrelated=True)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 3
    assert not read(f["marker"]).get("partial_merge")
    assert len(build(tmp_path)["entries"]) == 3


def test_partial_missing_source_pin_fails_closed(tmp_path):
    f = fixture(tmp_path)
    marker = tmp_path / "work/merged/batch-00001.json"
    data = read(marker); data["source_batch_ref"] = "b" * 40; write(marker, data)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 0
    assert read(f["local"]) == f["original"]


def test_partial_skipped_finding_never_mutates_canonical_ledger(tmp_path):
    f = fixture(tmp_path)
    result = read(f["result"])
    dog = result["decisions"][1]
    dog["action"] = "defer"; dog.pop("proposed_text")
    dog["canonical_finding"] = {"kind": "terminology", "confidence": "high",
                                "reason": "Old finding needs fresh context", "scope": "item",
                                "source_zh_cn": "\u72d7", "match_mode": "exact"}
    write(f["result"], result)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 2
    assert report["canonical_findings_reported"] == []
    assert read(tmp_path / "glossary/canonical_findings.json")["findings"] == []


def test_partial_unrelated_bridge_change_dynamic_proof_still_allows_exact(tmp_path):
    f = fixture(tmp_path)
    write(tmp_path / "glossary/source_bridge_terms.json", {"terms": [{
        "id": "unrelated.bridge", "zh_cn": ["\u9c7c"], "accepted": ["Ca"], "forbidden": ["bad"], "match_mode": "exact",
    }], "untrusted_sources": []})
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 2
    assert read(f["marker"])["admitted_uids"] == ["zhcn:bird", "zhcn:cat"]


def test_partial_result_digest_lf_crlf_same_runtime_bytes(tmp_path):
    f = fixture(tmp_path)
    f["result"].write_text(json.dumps(read(f["result"]), ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
    merge(tmp_path)
    raw = f["result"].read_bytes()
    assert b"\n" in raw
    f["result"].write_bytes(raw.replace(b"\n", b"\r\n"))
    assert len(build(tmp_path)["entries"]) == 2
    progress = translation_review(tmp_path, datetime.now(timezone.utc), 3)
    assert progress["resolved_entries"] == 2 and progress["invalid_partial_markers"] == 0


def test_partial_tampered_action_map_not_allowed_by_compiler_and_dashboard(tmp_path):
    f = fixture(tmp_path)
    merge(tmp_path)
    marker = read(f["marker"])
    # Self-consistent forged counts and partition still cannot override the
    # actual submitted action in the original result.
    marker["admitted_actions"]["zhcn:cat"] = "keep"
    marker["admitted_revision_uids"] = ["zhcn:bird"]
    marker["counts"] = {"keep": 1, "revise": 1}
    write(f["marker"], marker)
    assert build(tmp_path)["entries"] == []
    progress = translation_review(tmp_path, datetime.now(timezone.utc), 3)
    assert progress["invalid_partial_markers"] == 1 and progress["resolved_entries"] == 0


def test_invalid_result_held_while_independent_valid_batch_continues(tmp_path):
    f = fixture(tmp_path)
    batch = read(f["batch"]); result = read(f["result"]); completion = read(f["completion"]); claim = read(f["claim"])
    # Divide the exact pinned source UIDs across two disjoint assigned batches.
    bad_batch = {**batch, "items": batch["items"][:2]}
    bad_result = {**result, "completed_count": 2, "decisions": result["decisions"][:2]}
    bad_result["decisions"][1]["canonical_finding"] = "cf-not-an-object"
    write(f["batch"], bad_batch); write(f["result"], bad_result)
    plan_path = tmp_path / "work/translation_review/plans/p3-partial.json"
    plan = read(plan_path); new_bid = "p3-partial-b0002"; new_claim = "c2"
    bp = f"work/translation_review/batches/p3-partial/{new_bid}.json"
    rp = f"work/translation_review/results/{new_bid}/{new_claim}.json"
    cp = f"work/translation_review/completions/{new_bid}/{new_claim}.json"
    plan["batches"].append({"batch_id": new_bid, "batch_path": bp}); plan["batch_count"] = 2
    write(plan_path, plan)
    write(tmp_path/bp, {**batch, "batch_id": new_bid, "items": batch["items"][2:]})
    write(tmp_path/rp, {**result, "batch_id": new_bid, "claim_id": new_claim, "completed_count": 1, "decisions": result["decisions"][2:]})
    write(tmp_path/cp, {**completion, "batch_id": new_bid, "claim_id": new_claim, "result_path": rp})
    write(tmp_path/f"work/translation_review/claims/{new_bid}.json", {**claim, "batch_id": new_bid, "claim_id": new_claim, "partial_result_path": rp})
    originals = {p:p.read_bytes() for p in (f["result"], f["completion"], f["claim"])}
    report = merge(tmp_path)
    assert len(report["held_invalid_batches"]) == 1
    assert report["held_invalid_batches"][0]["batch_id"] == batch["batch_id"]
    assert report["merged_batches"] == [new_bid] and report["counts"]["revise"] == 1
    assert not f["marker"].exists() and read(f["local"]) == {"Cat":"Meo cu", "Dog":"Cho cu", "Bird":"Chim"}
    assert set(read(f["index"])["entries"]) == {"zhcn:bird"}
    assert all(p.read_bytes()==old for p,old in originals.items())
    assert {row["uid"] for row in build(tmp_path)["entries"]} == {"zhcn:bird"}


def test_stale_malformed_result_is_held_not_superseded_marker(tmp_path):
    f = fixture(tmp_path)
    (tmp_path / "GAME_CONTEXT.md").write_text("New global policy", encoding="utf-8")
    result = read(f["result"]); result["decisions"][0]["canonical_finding"] = "cf-not-object"; write(f["result"], result)
    original = f["result"].read_bytes()
    report = merge(tmp_path)
    assert len(report["held_invalid_batches"]) == 1
    assert not report["superseded_batches"] and not f["marker"].exists()
    assert read(f["local"]) == f["original"] and f["result"].read_bytes() == original
