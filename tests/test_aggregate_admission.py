"""An unowned or legacy-overlap marker is evidence, not coverage."""
from pathlib import Path
import json

import pytest

from scripts import aggregate_parallel_results as worker


def fixture(root: Path, batch=250, *, first=233, legacy=(), claim_worker="owner", marker_worker="owner", claim_status="complete", completed="2026-12-27T06:02:00Z", lease_end="2026-12-27T06:06:00Z", result_worker=None, existing=False):
    epoch = {"epoch":"zhcn-test", "source_commit":"source", "source_queue_git_commit":"queue", "task_size":20, "source_batch_pattern":"work/source_batches/batch-{batch:05d}.json", "first_parallel_batch":first, "legacy_completed_batches":list(legacy), "queue_total_batches":1645}
    task=f"batch-{batch:05d}-s00"; group=f"b{batch//100:04d}"; epoch_dir=root/"work/parallel/zhcn-test"
    paths={kind:epoch_dir/kind/group/(task+".json") for kind in ("claims","completed","results","aggregated")}
    source={"uid":f"zhcn:{batch}","kind":"text_data","source_text":"测试","source_fingerprint":"fingerprint","source_path":"text_data_dict.json","json_path":["1","2"]}
    source_batch={"batch":batch,"source_commit":"source","entries":[source]}
    result={"schema_version":1,"status":"complete","epoch":"zhcn-test","task_id":task,"batch":batch,"shard":0,"source_commit":"source","source_queue_git_commit":"queue","shard_start":0,"shard_end_exclusive":1,"translated_count":1,"entries":[{**source,"entry_index":0,"target_text":"Kiểm tra","reviewed":True}]}
    if result_worker is not None:result["worker_id"]=result_worker
    marker={"schema_version":1,"epoch":"zhcn-test","task_id":task,"batch":batch,"shard":0,"source_commit":"source","source_queue_git_commit":"queue","qa_passed":True,"entry_count":1,"worker_id":marker_worker,"completed_at":completed}
    claim={"epoch":"zhcn-test","task_id":task,"batch":batch,"shard":0,"worker_id":claim_worker,"source_commit":"source","source_queue_git_commit":"queue","status":claim_status,"claimed_at":"2026-12-27T06:00:00Z","lease_expires_at":lease_end}
    worker.write_json(epoch_dir/"epoch.json",epoch);worker.write_json(paths["completed"],marker);worker.write_json(paths["results"],result)
    if claim_worker is not None:worker.write_json(paths["claims"],claim)
    if existing:worker.write_json(paths["aggregated"],{"entry_count":1})
    target=root/"localized_data/text_data_dict.json";worker.write_json(target,{"1":{"2":"Existing reviewed target"}})
    return paths,target,source_batch


def test_valid_owned_completion_still_aggregates_after_lease_expired(tmp_path,monkeypatch):
    paths,target,source=fixture(tmp_path)
    monkeypatch.setattr(worker,"git_show_json",lambda *_:source)
    report=worker.aggregate(tmp_path)
    assert report["aggregated_entries"]==1 and report["summary"]["held"]==0
    assert paths["aggregated"].exists() and json.loads(target.read_text(encoding="utf8"))["1"]["2"]=="Kiểm tra"


@pytest.mark.parametrize("options,reason", [
    ({"batch":1},"legacy coverage overlap"),
    ({"batch":234,"legacy":(234,)},"legacy coverage overlap"),
    ({"claim_worker":None},"missing owner claim"),
    ({"claim_worker":"foreign"},"completion worker does not match owner claim"),
    ({"result_worker":"foreign"},"result worker does not match completion owner"),
    ({"completed":"2026-12-27T06:06:01Z"},"completion timestamp outside owner lease"),
])
def test_unadmitted_artifacts_held_without_quarantine_or_data_write(tmp_path,monkeypatch,options,reason):
    paths,target,source=fixture(tmp_path,**options)
    before={p:p.read_bytes() for p in (*paths.values(),target) if p.exists()}
    monkeypatch.setattr(worker,"git_show_json",lambda *_:pytest.fail("held work must not reach translation apply"))
    report=worker.aggregate(tmp_path)
    assert report["summary"]["held"]==1 and report["summary"]["new_tasks_aggregated"]==0 and report["summary"]["requeued_invalid"]==0
    assert any(reason in x for x in report["held_tasks"][0]["reasons"])
    assert not paths["aggregated"].exists()
    assert all(p.read_bytes()==b for p,b in before.items())
    assert not list((tmp_path/"work/parallel/zhcn-test").glob("quarantine/**/*"))


def test_previously_aggregated_legacy_unclaimed_marker_unchanged(tmp_path,monkeypatch):
    paths,target,source=fixture(tmp_path,batch=1,claim_worker=None,existing=True)
    before={p:p.read_bytes() for p in (*paths.values(),target) if p.exists()}
    monkeypatch.setattr(worker,"git_show_json",lambda *_:pytest.fail("existing aggregate unchanged"))
    report=worker.aggregate(tmp_path)
    assert report["summary"]["already_aggregated"]==1 and report["summary"]["held"]==0
    assert all(p.read_bytes()==b for p,b in before.items())


def test_released_claim_owner_marker_still_authoritative(tmp_path,monkeypatch):
    paths,target,source=fixture(tmp_path,claim_status="released")
    monkeypatch.setattr(worker,"git_show_json",lambda *_:source)
    assert worker.aggregate(tmp_path)["aggregated_entries"]==1


def test_project_identity_tail_holds_both_shards_even_if_templates_exist(tmp_path, monkeypatch):
    # 1645-like pinned batch: first shard all assets; second contains project
    # identity. Completing either must never count coverage or rewrite info.
    import copy
    paths, target, source = fixture(tmp_path, batch=1645)
    first = source["entries"][0]
    asset_path = "assets/example.json"
    entries = [{**first, "uid": f"zhcn:asset{i}", "source_path": asset_path,
                "json_path": [str(i)]} for i in range(38)]
    entries += [{**first, "uid": "zhcn:info-description", "source_path": "info.json",
                 "json_path": ["description"]},
                {**first, "uid": "zhcn:info-name", "source_path": "info.json",
                 "json_path": ["name"]}]
    source["entries"] = entries
    epoch_dir = tmp_path / "work/parallel/zhcn-test"
    prior_result = json.loads(paths["results"].read_text(encoding="utf-8"))
    prior_marker = json.loads(paths["completed"].read_text(encoding="utf-8"))
    prior_claim = json.loads(paths["claims"].read_text(encoding="utf-8"))
    all_paths = []
    for shard in (0, 1):
        taskid = f"batch-01645-s{shard:02d}"
        result, marker, claim = map(copy.deepcopy, (prior_result, prior_marker, prior_claim))
        result.update(task_id=taskid, shard=shard, shard_start=20*shard,
                      shard_end_exclusive=20*(shard+1), translated_count=20,
                      entries=[{**e, "entry_index": i, "target_text": "Kiểm tra", "reviewed": True}
                               for i, e in enumerate(entries[20*shard:20*(shard+1)], 20*shard)])
        marker.update(task_id=taskid, shard=shard, entry_count=20)
        claim.update(task_id=taskid, shard=shard)
        for kind, obj in (("results", result), ("completed", marker), ("claims", claim)):
            path = epoch_dir / kind / "b0016" / (taskid + ".json")
            worker.write_json(path, obj)
            all_paths.append(path)
    info = tmp_path / "localized_data/info.json"
    asset = tmp_path / "localized_data" / asset_path
    worker.write_json(info, {"name": "Tiếng Việt (AI)", "description": "Project identity"})
    worker.write_json(asset, {str(i): "source" for i in range(38)})
    before = {p: p.read_bytes() for p in [*all_paths, target, info, asset]}
    monkeypatch.setattr(worker, "git_show_json", lambda *_: source)
    report = worker.aggregate(tmp_path)
    assert report["aggregated_entries"] == 0
    assert len(report["pending_tasks"]) == 2
    assert all("project identity metadata" in item["reasons"][0] for item in report["pending_tasks"])
    assert not list((epoch_dir / "aggregated").rglob("*.json"))
    assert all(p.read_bytes() == raw for p, raw in before.items())
