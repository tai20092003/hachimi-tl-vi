from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.aggregate_parallel_results import aggregate
from scripts.build_progress_dashboard_v2 import translation
from scripts.reviewed_external_import import _digest, POLICY_PATH


ROOT = Path(__file__).resolve().parents[1]


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def commit(root: Path, message: str):
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", message)
    return git(root, "rev-parse", "HEAD")


def write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def td(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def fixture(root: Path, *, guarded=False):
    git(root, "init", "-q")
    source_commit = "a" * 40
    batch, shard = 250, 0
    epoch_name, group, task = "zhcn-test", "b0002", "batch-00250-s00"
    source_batch_path = "work/source_batches/batch-00250.json"
    sources = [
        {"uid": "zhcn:one", "kind": "text_data", "source_path": "text_data_dict.json", "json_path": ["3", "1"],
         "source_text": "\u6d4b\u8bd5", "source_fingerprint": td("\u6d4b\u8bd5")},
        {"uid": "zhcn:two", "kind": "text_data", "source_path": "text_data_dict.json", "json_path": ["3", "2"],
         "source_text": "\u52b2\u654c", "source_fingerprint": td("\u52b2\u654c")},
    ]
    write(root / source_batch_path, {"batch": batch, "source_commit": source_commit, "entries": sources})
    pin = commit(root, "Pinned source fixture")
    epoch_dir = root / "work/parallel" / epoch_name
    epoch = {"epoch": epoch_name, "source_commit": source_commit, "source_queue_git_commit": pin,
             "task_size": 20, "source_batch_pattern": "work/source_batches/batch-{batch:05d}.json",
             "first_parallel_batch": 233, "legacy_completed_batches": [], "queue_total_batches": 250}
    write(epoch_dir/"epoch.json", epoch)
    marker_path = epoch_dir / "completed" / group / f"{task}.json"
    result_path = epoch_dir / "results" / group / f"{task}.json"
    claim_path = epoch_dir / "claims" / group / f"{task}.json"
    agg_path = epoch_dir / "aggregated" / group / f"{task}.json"
    meta = {"schema_version": 1, "epoch": epoch_name, "task_id": task,
            "source_commit": source_commit, "source_queue_git_commit": pin}
    marker = {**meta, "qa_passed": True, "entry_count": 2, "worker_id": "external-producer",
              "completed_at": "2026-12-26T00:02:00Z"}
    result = {**meta, "batch": batch, "shard": shard, "status": "complete", "shard_start": 0,
              "shard_end_exclusive": 2, "translated_count": 2, "entries": [
                  {**sources[0], "entry_index": 0, "target_text": "Kiem tra", "reviewed": True},
                  {**sources[1], "entry_index": 1, "target_text": "Doi thu", "reviewed": True},
              ]}
    write(marker_path, marker); write(result_path, result)
    local_path = root / "localized_data/text_data_dict.json"
    write(local_path, {"3": {}})
    write(root / "glossary/term_registry.json", {"terms": [{
        "id": "test.rival", "zh_cn": ["劲敌"], "target_vi": "Kinh dich", "locked": True,
    }] if guarded else []})
    (root / "GAME_CONTEXT.md").write_text("Test game context", encoding="utf-8")
    (root / "TRANSLATION_REVIEW.md").write_text("Test semantic policy", encoding="utf-8")
    write(root / "src/hachimi_tl_vi/test_guard_identity.json", {"version": 1})
    write(root / "glossary/ui_community_terms.json", {"terms": []})
    write(root / "work/translation_progress.json", {"source_commit": source_commit, "source_total_entries": 20000,
          "queued_entries": 20000, "queue_total_batches": 250, "batch_size": 80, "translated_entries": 0})
    write(root / "work/parallel_state.json", {"current_epoch_metadata": f"work/parallel/{epoch_name}/epoch.json"})
    snapshot = commit(root, "Original external artifacts")
    candidate = copy.deepcopy(result)
    candidate["entries"][1]["target_text"] = "Kinh dich"
    prefix = root / "work/external_imports" / epoch_name / group / task
    candidate_path, manifest_path = prefix / "candidate.json", prefix / "manifest.json"
    write(candidate_path, candidate)
    manifest = {
        "schema_version": 1, "epoch": epoch_name, "task_id": task, "status": "reviewed_complete",
        "import_allowed": True, "approver": "repository_owner", "approval_ref": "Owner approved this synthetic test only",
        "origin_worker_id": "external-producer", "reviewer_id": "independent-reviewer",
        "snapshot": snapshot, "source_pin": pin, "source_commit": source_commit,
        "original_marker": {"path": marker_path.relative_to(root).as_posix(),
                            "git_blob": git(root, "rev-parse", f"{snapshot}:{marker_path.relative_to(root).as_posix()}")},
        "original_result": {"path": result_path.relative_to(root).as_posix(),
                            "git_blob": git(root, "rev-parse", f"{snapshot}:{result_path.relative_to(root).as_posix()}")},
        "source_batch": {"path": source_batch_path, "git_blob": git(root, "rev-parse", f"{pin}:{source_batch_path}")},
        "policy_snapshot": snapshot, "glossary_tree": git(root, "rev-parse", f"{snapshot}:glossary"),
        "guard_source_tree": git(root, "rev-parse", f"{snapshot}:src"),
        "global_context_blobs": {path: git(root, "rev-parse", f"{snapshot}:{path}") for path in ("GAME_CONTEXT.md", "TRANSLATION_REVIEW.md")},
        "candidate_result_sha256": _digest(candidate_path.read_bytes()),
        "review_decisions": [
            {"entry_index": i, "uid": old["uid"], "source_fingerprint": old["source_fingerprint"],
             "original_target_sha256": td(old["target_text"]), "candidate_target_sha256": td(new["target_text"]),
             "current_target_sha256": None, "semantic_decision": "keep" if i == 0 else "revise",
             "reason": "Independent semantic review of this synthetic source."}
            for i, (old, new) in enumerate(zip(result["entries"], candidate["entries"]))
        ],
    }
    write(manifest_path, manifest)
    policy_path = root / POLICY_PATH
    policy = {"schema_version": 1, "enabled": True, "approved_manifests": [
        {"epoch": epoch_name, "task_id": task, "approved_by": "repository_owner",
         "approval_ref": manifest["approval_ref"], "approved_at": "2026-12-26T00:03:00Z",
         "origin_worker_id": manifest["origin_worker_id"], "reviewer_id": manifest["reviewer_id"],
         "manifest_sha256": _digest(manifest_path.read_bytes())}]}
    write(policy_path, policy)
    commit(root, "Synthetic owner approval")
    return {"root": root, "epoch": epoch_dir/"epoch.json", "task": task, "marker": marker_path,
            "result": result_path, "claim": claim_path, "aggregated": agg_path, "local": local_path,
            "manifest": manifest_path, "candidate": candidate_path, "policy": policy_path}


def approve_updated_manifest(f, manifest):
    write(f["manifest"], manifest)
    policy = read(f["policy"])
    policy["approved_manifests"][0]["manifest_sha256"] = _digest(f["manifest"].read_bytes())
    write(f["policy"], policy)
    commit(f["root"], "Synthetic changed approval")


def assert_held(f):
    before = {k: f[k].read_bytes() for k in ("marker", "result", "local")}
    report = aggregate(f["root"], allow_reviewed_external_imports=True)
    assert report["summary"]["held"] == 1 and report["summary"]["new_tasks_aggregated"] == 0
    assert report["summary"]["requeued_invalid"] == 0 and report["imported_entries"] == 0
    assert not f["aggregated"].exists()
    assert all(f[k].read_bytes() == v for k, v in before.items())
    return report


def test_default_policy_and_scheduled_workflow_never_opt_in():
    policy = read(ROOT / POLICY_PATH)
    assert policy["enabled"] is False
    # Past explicit approvals remain durable evidence, not an enabled switch.
    records = policy["approved_manifests"]
    assert isinstance(records, list)
    seen = set()
    for approval in records:
        epoch, task = approval["epoch"], approval["task_id"]
        assert (epoch, task) not in seen
        seen.add((epoch, task))
        group = f"b{int(task[6:11]) // 100:04d}"
        manifest = ROOT / "work/external_imports" / epoch / group / task / "manifest.json"
        assert _digest(manifest.read_bytes()) == approval["manifest_sha256"]
        assert approval["approved_by"] == "repository_owner"
        assert read(manifest)["approval_ref"] == approval["approval_ref"]
        marker = ROOT / "work/parallel" / epoch / "aggregated" / group / f"{task}.json"
        if marker.exists():
            agg = read(marker)
            assert agg["origin"] == "reviewed_external_import"
            assert agg["import_provenance"]["manifest_sha256"] == approval["manifest_sha256"]
    workflow = (ROOT / ".github/workflows/aggregate-results.yml").read_text(encoding="utf-8")
    assert "--allow-reviewed-external-imports" not in workflow


def test_manual_cli_import_only_after_exact_explicit_approval(tmp_path):
    f = fixture(tmp_path)
    before = {k: f[k].read_bytes() for k in ("marker", "result")}
    default = aggregate(tmp_path)
    assert default["summary"]["held"] == 1 and default["imported_entries"] == 0
    assert not f["aggregated"].exists()
    run = subprocess.run([sys.executable, str(ROOT/"scripts/aggregate_parallel_results.py"),
                          "--repo-root", str(tmp_path), "--allow-reviewed-external-imports"],
                         cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")
    assert json.loads(run.stdout)["reviewed_external_imports"] == 1
    report = read(tmp_path/"work/aggregation_report.json")
    marker = read(f["aggregated"])
    assert report["imported_entries"] == 2 and report["aggregated_entries"] == 2
    assert marker["origin"] == "reviewed_external_import"
    provenance = marker["import_provenance"]
    assert provenance["reviewer_id"] == "independent-reviewer" and provenance["reviewed_entries"] == 2
    assert provenance["original_result_git_blob"] == read(f["manifest"])["original_result"]["git_blob"]
    assert read(f["local"]) == {"3": {"1": "Kiem tra", "2": "Kinh dich"}}
    assert not f["claim"].exists()
    assert all(f[k].read_bytes() == v for k, v in before.items())
    p = translation(tmp_path, datetime.now(timezone.utc))
    assert p["translated_entries"] == 2 and p["parallel_imported_entries"] == 2
    assert p["parallel_imported_tasks"] == 1 and p["external_import_approval_records"] == 1
    again = aggregate(tmp_path, allow_reviewed_external_imports=True)
    assert again["summary"]["already_aggregated"] == 1 and again["aggregated_entries"] == 0


@pytest.mark.parametrize("case", ["disabled_policy", "not_approved", "draft_false", "same_reviewer", "missing_decision",
    "duplicate_decision", "defer", "bad_source_fingerprint", "bad_original_target_hash", "bad_candidate_hash",
    "bad_current_baseline", "obsolete_pin", "wrong_original_path", "stale_glossary", "uncommitted_glossary",
    "foreign_claim", "legacy_overlap", "other_epoch_aggregate", "existing_target", "reviewed_uid",
    "tampered_original", "tampered_candidate", "invalid_candidate_guard", "uncommitted_approval",
    "malicious_manifest", "duplicate_approval", "stale_context", "stale_guard_source", "manufactured_worker", "legacy_marker", "corrupt_claim"])
def test_rejected_external_import_leaves_originals_and_data_untouched(tmp_path, case):
    f = fixture(tmp_path)
    manifest = read(f["manifest"]); policy = read(f["policy"])
    mchange = False
    if case == "disabled_policy":
        policy["enabled"] = False;write(f["policy"],policy);commit(tmp_path,"Disable approval")
    elif case == "not_approved":
        policy["approved_manifests"] = [];write(f["policy"],policy);commit(tmp_path,"No approvals")
    elif case == "draft_false":
        manifest["import_allowed"] = False;mchange=True
    elif case == "same_reviewer":
        manifest["reviewer_id"] = manifest["origin_worker_id"];policy["approved_manifests"][0]["reviewer_id"]=manifest["reviewer_id"];write(f["policy"],policy);mchange=True
    elif case == "missing_decision":
        manifest["review_decisions"].pop();mchange=True
    elif case == "duplicate_decision":
        manifest["review_decisions"][1] = manifest["review_decisions"][0];mchange=True
    elif case == "defer":
        manifest["review_decisions"][1]["semantic_decision"] = "defer";mchange=True
    elif case == "bad_source_fingerprint":
        manifest["review_decisions"][1]["source_fingerprint"] = "bad";mchange=True
    elif case == "bad_original_target_hash":
        manifest["review_decisions"][0]["original_target_sha256"] = "0"*64;mchange=True
    elif case == "bad_candidate_hash":
        manifest["candidate_result_sha256"] = "0"*64;mchange=True
    elif case == "bad_current_baseline":
        manifest["review_decisions"][0]["current_target_sha256"] = td("unexpected");mchange=True
    elif case == "obsolete_pin":
        manifest["source_pin"] = "b"*40;mchange=True
    elif case == "wrong_original_path":
        manifest["original_marker"]["path"] = "../wrong.json";mchange=True
    elif case in ("stale_glossary", "uncommitted_glossary"):
        write(tmp_path/"glossary/term_registry.json", {"terms": [{"id": "new", "zh_cn": ["\u52b2\u654c"], "target_vi": "Rival", "locked": True}]})
        if case == "stale_glossary":commit(tmp_path,"Changed glossary")
    elif case == "foreign_claim":
        write(f["claim"], {"worker_id": "foreign", "status": "active"})
        commit(tmp_path,"Foreign claim")
    elif case == "legacy_overlap":
        epoch=read(f["epoch"]);epoch["legacy_completed_batches"]=[250];write(f["epoch"],epoch);commit(tmp_path,"Legacy coverage")
    elif case == "other_epoch_aggregate":
        old=tmp_path/"work/parallel/other"
        write(old/"epoch.json", {"source_commit": "a"*40})
        write(old/"aggregated/b0002/batch-00250-s00.json", {"entry_count":2})
        commit(tmp_path,"Other existing coverage")
    elif case == "existing_target":
        write(f["local"],{"3":{"1":"Prior translated target"}});manifest["review_decisions"][0]["current_target_sha256"]=td("Prior translated target");mchange=True
    elif case == "reviewed_uid":
        write(tmp_path/"work/translation_review/reviewed_index.json",{"entries":{"zhcn:one":{"action":"keep"}}})
        commit(tmp_path,"Already reviewed source")
    elif case == "tampered_original":
        result=read(f["result"]);result["entries"][1]["target_text"]="Different";write(f["result"],result);commit(tmp_path,"Original altered")
    elif case == "tampered_candidate":
        candidate=read(f["candidate"]);candidate["entries"][1]["target_text"]="Different";write(f["candidate"],candidate);commit(tmp_path,"Candidate altered")
    elif case == "invalid_candidate_guard":
        candidate=read(f["candidate"]);candidate["entries"][1]["target_text"]="";write(f["candidate"],candidate)
        manifest["candidate_result_sha256"]=_digest(f["candidate"].read_bytes());manifest["review_decisions"][1]["candidate_target_sha256"]=td("");mchange=True
    elif case == "uncommitted_approval":
        policy["approved_manifests"][0]["approval_ref"]="Uncommitted change";write(f["policy"],policy)
    elif case == "malicious_manifest":
        f["manifest"].write_text("{broken",encoding="utf-8");policy["approved_manifests"][0]["manifest_sha256"]=_digest(f["manifest"].read_bytes());write(f["policy"],policy);commit(tmp_path,"Malformed manifest")
    elif case == "duplicate_approval":
        policy["approved_manifests"].append(policy["approved_manifests"][0]);write(f["policy"],policy);commit(tmp_path,"Ambiguous approvals")
    elif case == "stale_context":
        (tmp_path/"GAME_CONTEXT.md").write_text("New global semantic policy",encoding="utf-8");commit(tmp_path,"Context changed")
    elif case == "stale_guard_source":
        write(tmp_path/"src/hachimi_tl_vi/test_guard_identity.json",{"version":2});commit(tmp_path,"Guard source changed")
    elif case == "manufactured_worker":
        candidate=read(f["candidate"]);candidate["worker_id"]="fake-owner";write(f["candidate"],candidate)
        manifest["candidate_result_sha256"]=_digest(f["candidate"].read_bytes());mchange=True
    elif case == "legacy_marker":
        write(tmp_path/"work/merged/batch-00250.json",{"batch":250,"source_commit":"a"*40,"status":"merged"});commit(tmp_path,"Legacy marker")
    elif case == "corrupt_claim":
        f["claim"].parent.mkdir(parents=True,exist_ok=True);f["claim"].write_text("{broken",encoding="utf-8");commit(tmp_path,"Corrupt claim artifact")
    if mchange:
        approve_updated_manifest(f,manifest)
    assert_held(f)


def test_reviewed_candidate_may_correct_original_term_guard_failure(tmp_path):
    f = fixture(tmp_path, guarded=True)
    report = aggregate(tmp_path, allow_reviewed_external_imports=True)
    assert report["imported_entries"] == 2
    assert read(f["local"])["3"]["2"] == "Kinh dich"
    assert read(f["result"])["entries"][1]["target_text"] == "Doi thu"


def test_candidate_actual_current_term_guard_failure_stays_held(tmp_path):
    f = fixture(tmp_path, guarded=True)
    candidate=read(f["candidate"]);candidate["entries"][1]["target_text"]="Sai ten";write(f["candidate"],candidate)
    manifest=read(f["manifest"]);manifest["candidate_result_sha256"]=_digest(f["candidate"].read_bytes())
    manifest["review_decisions"][1]["candidate_target_sha256"]=td("Sai ten");approve_updated_manifest(f,manifest)
    report=assert_held(f)
    assert any("failed current guard" in reason for reason in report["held_tasks"][0]["reasons"])


def test_lf_crlf_checkout_does_not_change_approved_manifest_or_candidate_identity(tmp_path):
    f = fixture(tmp_path)
    for key in ("manifest","candidate","marker","result","policy"):
        p=f[key];data=p.read_bytes();p.write_bytes(data.replace(b"\n",b"\r\n"))
    report=aggregate(tmp_path,allow_reviewed_external_imports=True)
    assert report["imported_entries"]==2
