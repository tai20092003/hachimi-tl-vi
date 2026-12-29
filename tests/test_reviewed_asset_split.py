"""A reviewed split lets an asset tail merge without touching the pack identity."""
import copy
import hashlib
import json

import pytest

from scripts import aggregate_parallel_results as worker
from tests.test_aggregate_admission import fixture

ASSET = "assets/example.json"
INFO = {"name": "Tiếng Việt (AI)", "description": "Project identity"}


def _setup(root, monkeypatch, **changes):
    paths, _, source = fixture(root, batch=1645)
    first = source["entries"][0]
    entries = [{**first, "uid": f"zhcn:asset{i}", "source_path": ASSET, "json_path": ["rows", str(i), "text"]} for i in range(38)]
    entries += [{**first, "uid": f"zhcn:info-{key}", "source_path": "info.json", "json_path": [key]} for key in ("description", "name")]
    source["entries"] = entries
    epoch_dir = root / "work/parallel/zhcn-test"
    base = {kind: json.loads(paths[kind].read_text(encoding="utf-8")) for kind in ("results", "completed", "claims")}
    for shard in (0, 1):
        task = f"batch-01645-s{shard:02d}"
        start = 20 * shard
        for kind, value in copy.deepcopy(base).items():
            value.update(task_id=task, shard=shard)
            if kind == "results":
                value.update(shard_start=start, shard_end_exclusive=start + 20, translated_count=20, entries=[
                    {**entry, "entry_index": i, "target_text": "Kiểm tra", "reviewed": True}
                    for i, entry in enumerate(entries[start:start + 20], start)])
            if kind == "completed":
                value.update(entry_count=20)
            worker.write_json(epoch_dir / kind / "b0016" / f"{task}.json", value)
    worker.write_json(root / "localized_data/info.json", INFO)
    worker.write_json(root / "localized_data" / ASSET, {"rows": [{"text": first["source_text"], "size": i} for i in range(38)]})
    split = {
        "schema_version": 1, "status": "reviewed_complete", "epoch": "zhcn-test", "batch": 1645,
        "source_commit": "source", "source_queue_git_commit": "queue", "reviewer_id": "reviewer", "approval_ref": "approval",
        "templates": {ASSET: "0" * 64},
        "preserved_identity_entries": [{"entry_index": i, "uid": entries[i]["uid"], "json_path": entries[i]["json_path"]} for i in (38, 39)],
        **changes,
    }
    worker.write_json(root / "work/asset_splits/zhcn-test/batch-01645.json", split)
    monkeypatch.setattr(worker, "git_show_json", lambda *_: source)
    return epoch_dir


def test_reviewed_split_merges_assets_and_keeps_project_identity(tmp_path, monkeypatch):
    epoch_dir = _setup(tmp_path, monkeypatch)
    report = worker.aggregate(tmp_path)
    assert report["summary"]["new_tasks_aggregated"] == 2 and not report["pending_tasks"]
    assert report["aggregated_entries"] == 38
    assert json.loads((tmp_path / "localized_data/info.json").read_text(encoding="utf-8")) == INFO
    rows = json.loads((tmp_path / "localized_data" / ASSET).read_text(encoding="utf-8"))["rows"]
    assert rows == [{"text": "Kiểm tra", "size": i} for i in range(38)]
    marker = json.loads((epoch_dir / "aggregated/b0016/batch-01645-s01.json").read_text(encoding="utf-8"))
    assert marker["entry_count"] == 20 and marker["project_identity_entries_preserved"] == 2


@pytest.mark.parametrize("changes", [
    {"status": "draft"}, {"source_commit": "other"}, {"preserved_identity_entries": []},
    {"templates": {}}, {"approval_ref": ""}, {"reviewer_id": None},
    {"revised_targets": [{"entry_index": 39, "uid": "zhcn:info-name", "original_target_sha256": "x", "target_text": "x", "reason": "x"}]},
])
def test_incomplete_split_keeps_both_shards_pending(tmp_path, monkeypatch, changes):
    _setup(tmp_path, monkeypatch, **changes)
    report = worker.aggregate(tmp_path)
    assert report["aggregated_entries"] == 0 and len(report["pending_tasks"]) == 2


def test_changed_template_text_is_not_overwritten(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    path = tmp_path / "localized_data" / ASSET
    document = json.loads(path.read_text(encoding="utf-8"))
    document["rows"][3]["text"] = "khác"
    worker.write_json(path, document)
    report = worker.aggregate(tmp_path)
    assert [x["task_id"] for x in report["pending_tasks"]] == ["batch-01645-s00"]


def _revision(original):
    digest = hashlib.sha256(original.encode("utf-8")).hexdigest()
    return {"revised_targets": [{"entry_index": 2, "uid": "zhcn:asset2", "original_target_sha256": digest,
                                 "target_text": "Kiểm tra lại", "reason": "reviewed wording"}]}


def test_reviewed_revision_replaces_only_its_own_entry(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, **_revision("Kiểm tra"))
    assert worker.aggregate(tmp_path)["aggregated_entries"] == 38
    rows = json.loads((tmp_path / "localized_data" / ASSET).read_text(encoding="utf-8"))["rows"]
    assert [i for i, row in enumerate(rows) if row["text"] == "Kiểm tra lại"] == [2]


def test_revision_of_changed_text_holds_the_shard(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, **_revision("bản cũ"))
    report = worker.aggregate(tmp_path)
    assert [x["task_id"] for x in report["pending_tasks"]] == ["batch-01645-s00"]
    assert not report["requeued_invalid_tasks"]
