"""Manual, exact, already-aggregated translation correction; no new coverage.

A committed manifest describes independently reviewed replacements for existing
targets. Validate everything before any local change. Run in the serial
maintenance checkout; no workflow invocation, push, claim creation, or marker
editing occurs here. An explicit digest and active exact maintenance lease
are required for apply; otherwise the command is a read-only preflight.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
from typing import Any

from hachimi_tl_vi.parallel import set_json_path, structural_qa, task_slice
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
try:
    from scripts.reviewed_external_import import (
        ImportRejected, _committed_raw, _current_target, _digest, _git, _object,
        _oid, _relative, _require, _text_digest,
    )
    from scripts.source_queue_recovery import accepted_recovered_queue_refs
    from scripts.translation_review_common import semantic_guard_flags
except ModuleNotFoundError:
    from reviewed_external_import import (
        ImportRejected, _committed_raw, _current_target, _digest, _git, _object,
        _oid, _relative, _require, _text_digest,
    )
    from source_queue_recovery import accepted_recovered_queue_refs
    from translation_review_common import semantic_guard_flags

ROOT = "work/post_aggregate_corrections"
IDENTITY = re.compile(r"[A-Za-z0-9_-]+\Z")
SHA = re.compile(r"[a-f0-9]{40}\Z")
TASK = re.compile(r"batch-(\d{5})-s(\d{2})\Z")
CONTEXT = ("GAME_CONTEXT.md", "TRANSLATION_REVIEW.md")
MAINTENANCE = "work/orchestration/maintenance_claim.json"


def iso(value: Any) -> datetime:
    d = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    _require(d.tzinfo is not None, "missing timezone")
    return d


def read_at(root: Path, ref: str, path: str) -> dict[str, Any]:
    return _object(_git(root, "show", f"{ref}:{path}"), path)


def same_blob(root: Path, head: str, snapshot: str, path: str, expected: Any) -> dict[str, Any]:
    raw, blob = _committed_raw(root, head, path)
    _require(blob == expected == _oid(root, snapshot, path), f"historical artifact changed: {path}")
    return _object(raw, path)


def json_value(document: Any, path: list[Any]) -> str:
    for key in path:
        if isinstance(document, list):
            _require(type(key) is int and 0 <= key < len(document), "invalid existing array path")
            document = document[key]
        elif isinstance(document, dict):
            _require(str(key) in document, "missing existing target")
            document = document[str(key)]
        else:
            raise ImportRejected("existing target path is not a container")
    _require(isinstance(document, str), "existing target not a string")
    return document


def assert_lease(root: Path, head: str, claim_id: str | None) -> None:
    raw, _ = _committed_raw(root, head, MAINTENANCE)
    claim = _object(raw, "maintenance claim")
    now = datetime.now(timezone.utc)
    _require(isinstance(claim_id, str) and bool(claim_id) and claim.get("claim_id") == claim_id and
             claim.get("status") == "active" and claim.get("stage") == "finalizing" and
             iso(claim["claimed_at"]) <= now < iso(claim["lease_expires_at"]),
             "apply requires exact active finalizing maintenance lease")


def guard_flags(guard: TranslationQualityGuard, source: dict[str, Any], target: str) -> list[str]:
    qa = structural_qa(source["source_text"], target, source_path=source["source_path"], json_path=source["json_path"])
    native = guard.validate(source["source_text"], target, uid=source["uid"],
        key=source["json_path"][0], source_path=source["source_path"], json_path=source["json_path"])
    semantic = semantic_guard_flags(source["source_text"], target, source_path=source["source_path"], json_path=source["json_path"])
    return list(qa["errors"]) + native + [f"semantic:{flag}" for flag in semantic]


def correct(root: Path, manifest_path: Path, expected_sha256: str, *, apply: bool = False,
            claim_id: str | None = None) -> dict[str, Any]:
    root = root.resolve()
    head = _oid(root, "HEAD")
    # Existing evidence must be discovered from immutable Git, not sparse
    # worktree existence. A required tracked file that is absent locally
    # fails closed rather than pretending its claim/marker/index is absent.
    committed_paths = set(_git(root, "ls-tree", "-r", "--name-only", "-z", head, "--", "work").decode("utf-8").split("\0"))
    relative = _relative(root, manifest_path)
    raw, _ = _committed_raw(root, head, relative)
    _require(_digest(raw) == expected_sha256, "manifest digest differs from explicit reviewed digest")
    m = _object(raw, "post-aggregate correction manifest")
    name, epoch_name = m.get("correction_id"), m.get("epoch")
    _require(isinstance(name, str) and bool(IDENTITY.fullmatch(name)) and
             isinstance(epoch_name, str) and bool(IDENTITY.fullmatch(epoch_name)), "invalid correction/epoch identity")
    _require(relative == f"{ROOT}/manifests/{name}.json", "correction manifest path mismatch")
    _require(m.get("schema_version") == 1 and m.get("status") == "reviewed_complete" and
             isinstance(m.get("reviewer_id"), str) and bool(m["reviewer_id"].strip()) and
             isinstance(m.get("approval_ref"), str) and bool(m["approval_ref"].strip()),
             "complete reviewed correction and owner authorization reference required")
    receipt_rel = f"{ROOT}/applied/{name}.json"
    receipt_path = root / receipt_rel
    _require(receipt_rel not in committed_paths and not receipt_path.exists() and not receipt_path.is_symlink(), "correction manifest already applied")
    if apply:
        assert_lease(root, head, claim_id)
    snapshot, policy = m.get("snapshot"), m.get("policy_snapshot")
    for ref in (snapshot, policy, m.get("source_pin")):
        _require(isinstance(ref, str) and bool(SHA.fullmatch(ref)), "invalid immutable Git reference")
    for ref in (snapshot, policy):
        _git(root, "merge-base", "--is-ancestor", ref, head)
    _require(not _git(root, "status", "--porcelain", "--untracked-files=all", "--", "localized_data",
                      "glossary", "src", "scripts", *CONTEXT, "work/parallel", "work/source_queue_recovery.json",
                      "work/translation_review", "work/merged", ROOT).strip(),
             "correction requires committed, clean target, source, policy and review state")
    for path, key in (("glossary", "glossary_tree"), ("src", "guard_source_tree"), ("scripts", "qa_scripts_tree")):
        _require(m.get(key) == _oid(root, policy, path) == _oid(root, head, path), f"obsolete {path} policy")
    _require(m.get("global_context_blobs") == {p: _oid(root, policy, p) for p in CONTEXT} ==
             {p: _oid(root, head, p) for p in CONTEXT}, "obsolete review context")
    prefix = f"work/parallel/{epoch_name}"
    ep_raw, _ = _committed_raw(root, head, f"{prefix}/epoch.json")
    ep = _object(ep_raw, "current epoch")
    _require(ep.get("epoch") == epoch_name and ep.get("source_commit") == m.get("source_commit") and
             ep.get("source_queue_git_commit") == m.get("source_pin"), "obsolete correction epoch/source pin")
    pin = ep["source_queue_git_commit"]
    recovered = accepted_recovered_queue_refs(root, pin, ep["source_commit"])
    reviewed = {}
    reviewed_path = "work/translation_review/reviewed_index.json"
    if reviewed_path in committed_paths:
        rr, _ = _committed_raw(root, head, reviewed_path)
        reviewed = _object(rr, "retrospective reviewed index").get("entries")
        _require(isinstance(reviewed, dict), "invalid retrospective reviewed index")
    plan_uids = set()
    plan_rel = "work/translation_review/active_plan.json"
    if plan_rel in committed_paths:
        ar, _ = _committed_raw(root, head, plan_rel)
        active = _object(ar, "active review plan")
        pattern = active.get("batch_path_pattern")
        _require(isinstance(pattern, str) and pattern.startswith("work/translation_review/batches/") and
                 ".." not in pattern and type(active.get("batch_count")) is int and active["batch_count"] >= 0,
                 "invalid active retrospective plan")
        # Use exact active plan file paths and their pinned UIDs; do not touch any.
        batch_paths = [pattern.format(index=i) for i in range(1, active["batch_count"] + 1)]
        for bp in batch_paths:
            br, _ = _committed_raw(root, head, bp)
            obj = _object(br, "active review batch")
            rows = obj.get("items")
            _require(isinstance(rows, list), "invalid active review items")
            plan_uids.update(x["uid"] for x in rows)
    tasks = m.get("tasks")
    decisions = m.get("decisions")
    _require(isinstance(tasks, list) and bool(tasks) and isinstance(decisions, list) and bool(decisions),
             "missing correction tasks/decisions")
    by_task = {}
    cached_batches = {}
    for t in tasks:
        _require(isinstance(t, dict) and isinstance(t.get("task_id"), str), "invalid task metadata")
        task = t["task_id"]
        match = TASK.fullmatch(task)
        _require(match is not None and task not in by_task, "invalid/duplicate task")
        batch, shard = map(int, match.groups())
        _require(batch >= int(ep["first_parallel_batch"]) and batch not in ep["legacy_completed_batches"] and
                 f"work/merged/batch-{batch:05d}.json" not in committed_paths,
                 "legacy overlap: use retrospective review")
        group, filename = f"b{batch // 100:04d}", f"{task}.json"
        marker = f"{prefix}/aggregated/{group}/{filename}"
        source_path = f"work/source_batches/batch-{batch:05d}.json"
        _require(t.get("aggregate_marker_path") == marker and t.get("source_batch_path") == source_path and
                 ep["source_batch_pattern"].format(batch=batch) == source_path, "correction provenance path mismatch")
        agg = same_blob(root, head, snapshot, marker, t.get("aggregate_marker_blob"))
        _require(agg.get("epoch") == epoch_name and agg.get("task_id") == task and
                 agg.get("source_commit") == ep["source_commit"] and
                 agg.get("source_queue_git_commit") in (pin, *recovered), "prior aggregate identity/pin mismatch")
        # Already-applied marker is the coverage provenance; existing tasks must not be claimed again.
        for other_marker in committed_paths:
            if other_marker.startswith("work/parallel/") and other_marker.endswith(f"/aggregated/{group}/{filename}"):
                _require(other_marker == marker, "multiple aggregate records for source task")
        for cp in sorted(p for p in committed_paths if p.startswith("work/parallel/") and p.endswith(f"/claims/{group}/{filename}")):
            claim_raw, _ = _committed_raw(root, head, cp)
            claim = _object(claim_raw, "existing task claim")
            _require(claim.get("status") in {"active", "complete", "released"}, "unrecognized task claim")
            _require(claim["status"] != "active" or iso(claim["lease_expires_at"]) <= datetime.now(timezone.utc),
                     "live task claim prevents correction")
        _require(_oid(root, pin, source_path) == t.get("source_batch_blob"), "pinned source batch changed")
        if batch not in cached_batches:
            cached_batches[batch] = read_at(root, pin, source_path)
        sb = cached_batches[batch]
        _require(sb.get("batch") == batch and sb.get("source_commit") == ep["source_commit"] and
                 isinstance(sb.get("entries"), list), "invalid pinned source batch")
        start, end = task_slice(len(sb["entries"]), shard, int(ep["task_size"]))
        _require(end > start and agg.get("entry_count") == end-start, "prior aggregate coverage mismatch")
        by_task[task] = (sb["entries"], start, end)
    guard = TranslationQualityGuard(root/"glossary")
    docs, snapshots = {}, {}
    seen, seen_paths, used = set(), set(), set()
    applied = []
    for d in decisions:
        _require(isinstance(d, dict) and d.get("task_id") in by_task and type(d.get("entry_index")) is int and
                 d.get("semantic_decision") == "revise" and isinstance(d.get("reason"), str) and bool(d["reason"].strip()),
                 "invalid semantic revision decision")
        task, idx = d["task_id"], d["entry_index"]
        sources, start, end = by_task[task]
        _require(start <= idx < end, "revision index outside already-aggregated shard")
        source = sources[idx]
        for field in ("uid", "kind", "source_path", "json_path", "source_text", "source_fingerprint"):
            _require(d.get(field) == source[field], f"pinned source identity mismatch: {field}")
        uid, sp, jp = source["uid"], source["source_path"], source["json_path"]
        location = (sp, tuple(str(x) for x in jp))
        _require(uid not in seen and location not in seen_paths and uid not in reviewed and uid not in plan_uids,
                 "duplicate or retrospective review-overlapping correction")
        seen.add(uid); seen_paths.add(location); used.add(task)
        old = _current_target(root, source, docs)
        _require(isinstance(old, str) and old and old != source["source_text"], "missing or untranslated existing target")
        if sp not in snapshots:
            snapshots[sp] = read_at(root, snapshot, f"localized_data/{sp}")
        _require(json_value(snapshots[sp], jp) == old and _text_digest(old) == d.get("current_target_sha256"),
                 "current target changed since exact semantic review")
        old_flags = guard_flags(guard, source, old)
        _require(bool(old_flags) and sorted(old_flags) == sorted(d.get("prior_guard_errors", [])),
                 "prior guard finding changed or no longer exists")
        new = d.get("candidate_target")
        _require(isinstance(new, str) and bool(new.strip()) and new != old and new != source["source_text"] and
                 _text_digest(new) == d.get("candidate_target_sha256"), "invalid candidate target/digest")
        _require(not guard_flags(guard, source, new), f"candidate current QA failed: {uid}")
        set_json_path(docs[sp], jp, new)
        applied.append({"uid":uid,"task_id":task,"entry_index":idx,"source_fingerprint":source["source_fingerprint"],
                        "current_target_sha256":d["current_target_sha256"],"candidate_target_sha256":d["candidate_target_sha256"]})
    _require(used == set(by_task), "manifest includes unused aggregate tasks")
    _require(_oid(root,"HEAD") == head, "repository HEAD changed during correction validation")
    report = {"schema_version":1,"correction_id":name,"manifest_sha256":expected_sha256,
              "validated_against":head,"source_pin":pin,"reviewer_id":m["reviewer_id"],
              "approval_ref":m["approval_ref"],"corrected_entries":len(applied),"coverage_delta":0,
              "changed_documents":len(docs),"tasks":len(by_task),"decisions":applied,"applied":apply}
    if apply:
        assert_lease(root, head, claim_id)
        # This is a local isolated checkout; preserve original bytes on an I/O failure.
        prior = {}
        try:
            for sp, doc in docs.items():
                path = root/"localized_data"/sp
                prior[path] = path.read_bytes()
                path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
            receipt_path.parent.mkdir(parents=True,exist_ok=True)
            receipt_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
        except OSError:
            for path, data in prior.items():
                path.write_bytes(data)
            if receipt_path.exists():
                receipt_path.unlink()
            raise
    return report


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",type=Path,default=Path("."))
    parser.add_argument("--manifest",required=True,type=Path)
    parser.add_argument("--expected-sha256",required=True)
    parser.add_argument("--apply",action="store_true")
    parser.add_argument("--claim-id")
    args=parser.parse_args()
    path=args.manifest if args.manifest.is_absolute() else args.repo_root/args.manifest
    try:
        print(json.dumps(correct(args.repo_root,path,args.expected_sha256,apply=args.apply,claim_id=args.claim_id),ensure_ascii=False))
    except (ImportRejected,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print(json.dumps({"applied":False,"coverage_delta":0,"error":str(exc)},ensure_ascii=False))
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
