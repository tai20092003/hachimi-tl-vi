from __future__ import annotations

import json
import copy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.correct_post_aggregate import correct, guard_flags, ROOT
from scripts.reviewed_external_import import _digest, _text_digest, ImportRejected
from hachimi_tl_vi.translation_guard import TranslationQualityGuard


def git(root, *args):
    return subprocess.check_output(["git","-C",str(root),*args], text=True).strip()


def write(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def commit(root):
    git(root,"add",".")
    git(root,"-c","user.name=Test","-c","user.email=test@example.com","commit","-qm","test fixture")
    return git(root,"rev-parse","HEAD")


def fixture(root):
    git(root,"init","-q")
    src_path="work/source_batches/batch-00250.json"
    source_commit="a"*40
    src={"uid":"zhcn:one","kind":"text_data","source_path":"text_data_dict.json","json_path":["3","1"],
         "source_text":"测试3","source_fingerprint":_text_digest("测试3")}
    write(root/src_path,{"batch":250,"source_commit":source_commit,"entries":[src]})
    pin=commit(root)
    ep="zhcn-test"; task="batch-00250-s00"; prefix=f"work/parallel/{ep}"
    marker=f"{prefix}/aggregated/b0002/{task}.json"
    write(root/f"{prefix}/epoch.json",{"epoch":ep,"source_commit":source_commit,"source_queue_git_commit":pin,
        "task_size":20,"first_parallel_batch":233,"legacy_completed_batches":[],
        "source_batch_pattern":"work/source_batches/batch-{batch:05d}.json"})
    write(root/marker,{"epoch":ep,"task_id":task,"source_commit":source_commit,
                       "source_queue_git_commit":pin,"entry_count":1})
    write(root/f"{prefix}/results/b0002/{task}.json",{"original":True})
    write(root/f"{prefix}/completed/b0002/{task}.json",{"original":True})
    localized=root/"localized_data/text_data_dict.json"; old="Kiểm tra"; new="Kiểm tra 3"
    write(localized,{"3":{"1":old,"2":"Other"}})
    write(root/"glossary/term_registry.json",{"terms":[]})
    write(root/"glossary/ui_community_terms.json",{"terms":[]})
    write(root/"src/guard_fixture.json",{"version":1})
    write(root/"scripts/qa_fixture.json",{"version":1})
    (root/"GAME_CONTEXT.md").write_text("context",encoding="utf-8")
    (root/"TRANSLATION_REVIEW.md").write_text("review policy",encoding="utf-8")
    now=datetime.now(timezone.utc)
    lease={"claim_id":"serial-fixture","status":"active","stage":"finalizing","claimed_at":(now-timedelta(minutes=1)).isoformat(),
           "lease_expires_at":(now+timedelta(minutes=10)).isoformat()}
    write(root/"work/orchestration/maintenance_claim.json",lease)
    snapshot=commit(root)
    old_flags=guard_flags(TranslationQualityGuard(root/"glossary"),src,old)
    assert old_flags and not guard_flags(TranslationQualityGuard(root/"glossary"),src,new)
    m={"schema_version":1,"status":"reviewed_complete","reviewer_id":"fixture-reviewer",
       "approval_ref":"Synthetic authorized ordinary QA correction","correction_id":"fixture",
       "snapshot":snapshot,"epoch":ep,"source_commit":source_commit,"source_pin":pin,
       "policy_snapshot":snapshot,"glossary_tree":git(root,"rev-parse",f"{snapshot}:glossary"),
       "guard_source_tree":git(root,"rev-parse",f"{snapshot}:src"),
       "qa_scripts_tree":git(root,"rev-parse",f"{snapshot}:scripts"),
       "global_context_blobs":{p:git(root,"rev-parse",f"{snapshot}:{p}") for p in ("GAME_CONTEXT.md","TRANSLATION_REVIEW.md")},
       "tasks":[{"task_id":task,"aggregate_marker_path":marker,"aggregate_marker_blob":git(root,"rev-parse",f"{snapshot}:{marker}"),
                 "source_batch_path":src_path,"source_batch_blob":git(root,"rev-parse",f"{pin}:{src_path}")}],
       "decisions":[{**src,"task_id":task,"entry_index":0,"semantic_decision":"revise","reason":"Restore exact 3.",
                     "current_target_sha256":_text_digest(old),"candidate_target":new,
                     "candidate_target_sha256":_text_digest(new),"prior_guard_errors":old_flags}]}
    path=root/f"{ROOT}/manifests/fixture.json"
    write(path,m);commit(root)
    return m,path,localized,marker,prefix,task


def test_default_dry_run_and_explicit_lease_no_coverage(tmp_path):
    m,path,localized,marker,prefix,task=fixture(tmp_path)
    dig=_digest(path.read_bytes()); before=git(tmp_path,"rev-parse","HEAD")
    prior={p:p.read_bytes() for p in (tmp_path/prefix).rglob("*.json")}
    report=correct(tmp_path,path,dig)
    assert report["corrected_entries"]==1 and report["coverage_delta"]==0 and report["applied"] is False
    assert git(tmp_path,"status","--porcelain")==""
    assert read(localized)["3"]["1"]=="Kiểm tra"
    report=correct(tmp_path,path,dig,apply=True,claim_id="serial-fixture")
    assert report["applied"] and report["coverage_delta"]==0
    assert read(localized)=={"3":{"1":"Kiểm tra 3","2":"Other"}}
    assert all(p.read_bytes()==raw for p,raw in prior.items())
    assert git(tmp_path,"rev-parse","HEAD")==before
    assert read(tmp_path/f"{ROOT}/applied/fixture.json")["decisions"][0]["uid"]=="zhcn:one"
    with pytest.raises(ImportRejected,match="already applied"):
        correct(tmp_path,path,dig)


@pytest.mark.parametrize("case",["digest","draft","uid","source_text","source_fingerprint","candidate_hash","guard",
    "old_hash","stale_current","missing_target","uncommitted_target","changed_marker","wrong_pin","legacy",
    "missing_aggregate","duplicate","out_of_shard","reviewed_uid","active_review","other_aggregate","foreign_claim",
    "stale_policy","stale_qa_scripts","wrong_lease","expired_lease","changed_context","no_reason","wrong_manifest_path","no_old_flag"])
def test_fail_closed_no_target_or_receipt_mutation(tmp_path,case):
    m,path,localized,marker,prefix,task=fixture(tmp_path)
    d=m["decisions"][0]; t=m["tasks"][0]; lease_path=tmp_path/"work/orchestration/maintenance_claim.json"
    if case=="digest": pass
    elif case=="draft": m["status"]="draft"
    elif case=="uid": d["uid"]="zhcn:wrong"
    elif case=="source_text": d["source_text"]="wrong"
    elif case=="source_fingerprint": d["source_fingerprint"]="b"*64
    elif case=="candidate_hash": d["candidate_target_sha256"]="b"*64
    elif case=="guard": d["candidate_target"]="Kiểm tra 2";d["candidate_target_sha256"]=_text_digest(d["candidate_target"])
    elif case=="old_hash": d["current_target_sha256"]="b"*64
    elif case=="stale_current": write(localized,{"3":{"1":"Changed","2":"Other"}})
    elif case=="missing_target": write(localized,{"3":{"2":"Other"}})
    elif case=="uncommitted_target": pass
    elif case=="changed_marker": write(tmp_path/marker,{**read(tmp_path/marker),"modified":True})
    elif case=="wrong_pin": m["source_pin"]="b"*40
    elif case=="legacy": ep=tmp_path/prefix/"epoch.json"; write(ep,{**read(ep),"legacy_completed_batches":[250]})
    elif case=="missing_aggregate": (tmp_path/marker).unlink()
    elif case=="duplicate": m["decisions"].append(copy.deepcopy(d))
    elif case=="out_of_shard": d["entry_index"]=1
    elif case=="reviewed_uid": write(tmp_path/"work/translation_review/reviewed_index.json",{"entries":{"zhcn:one":{}}})
    elif case=="active_review":
        p="work/translation_review/batches/p/p-b{index:04d}.json"
        write(tmp_path/"work/translation_review/active_plan.json",{"batch_path_pattern":p,"batch_count":1})
        write(tmp_path/p.format(index=1),{"items":[{"uid":"zhcn:one"}]})
    elif case=="other_aggregate": write(tmp_path/marker.replace("zhcn-test","zhcn-other"),read(tmp_path/marker))
    elif case=="foreign_claim":
        write(tmp_path/f"{prefix}/claims/b0002/{task}.json",{"status":"active","lease_expires_at":(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat()})
    elif case=="stale_policy": write(tmp_path/"glossary/term_registry.json",{"terms":[],"changed":True})
    elif case=="stale_qa_scripts": write(tmp_path/"scripts/qa_fixture.json",{"version":2})
    elif case=="wrong_lease": pass
    elif case=="expired_lease": write(lease_path,{**read(lease_path),"lease_expires_at":(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()})
    elif case=="changed_context": (tmp_path/"GAME_CONTEXT.md").write_text("changed",encoding="utf-8")
    elif case=="no_reason": d["reason"]=""
    elif case=="wrong_manifest_path": path=path.with_name("other.json")
    elif case=="no_old_flag": d["prior_guard_errors"]=[]
    write(path,m)
    # Git test fixture always has a committed change, even for digest/lease cases.
    (tmp_path/"test-change").write_text(case,encoding="utf-8")
    commit(tmp_path)
    if case=="uncommitted_target": write(localized,{"3":{"1":"Uncommitted","2":"Other"}})
    baseline=localized.read_bytes()
    digest="b"*64 if case=="digest" else _digest(path.read_bytes())
    claim="wrong-claim" if case=="wrong_lease" else "serial-fixture"
    with pytest.raises((ImportRejected,subprocess.SubprocessError)):
        correct(tmp_path,path,digest,apply=True,claim_id=claim)
    assert localized.read_bytes()==baseline
    assert not (tmp_path/f"{ROOT}/applied/fixture.json").exists()


@pytest.mark.parametrize("hidden", ["reviewed_uid", "legacy_marker", "foreign_claim", "other_aggregate"])
def test_hidden_tracked_evidence_is_never_treated_as_absent(tmp_path, hidden):
    m,path,localized,marker,prefix,task=fixture(tmp_path)
    if hidden=="reviewed_uid":
        rel="work/translation_review/reviewed_index.json"
        payload={"entries":{"zhcn:one":{}}}
    elif hidden=="legacy_marker":
        rel="work/merged/batch-00250.json";payload={"batch":250}
    elif hidden=="foreign_claim":
        rel=f"{prefix}/claims/b0002/{task}.json"
        payload={"status":"active","lease_expires_at":(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat()}
    else:
        rel=marker.replace("zhcn-test","zhcn-other");payload=read(tmp_path/marker)
    write(tmp_path/rel,payload);commit(tmp_path)
    git(tmp_path,"update-index","--skip-worktree",rel)
    (tmp_path/rel).unlink()
    baseline=localized.read_bytes()
    with pytest.raises((ImportRejected,subprocess.SubprocessError)):
        correct(tmp_path,path,_digest(path.read_bytes()),apply=True,claim_id="serial-fixture")
    assert localized.read_bytes()==baseline
    assert not (tmp_path/f"{ROOT}/applied/fixture.json").exists()


def test_semantic_tripwire_is_not_silently_ignored(tmp_path):
    m,path,localized,marker,prefix,task=fixture(tmp_path)
    source={**m["decisions"][0],"source_text":"无法使用"}
    flags=guard_flags(TranslationQualityGuard(tmp_path/"glossary"),source,"Có thể sử dụng")
    assert "semantic:negation_capability_risk" in flags
