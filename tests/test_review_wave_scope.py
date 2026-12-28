import json

import pytest

from scripts import review_wave_scope as scope
from scripts.sync_hachimi_source import make_record

SOURCE = "c" * 40
OLD = "a" * 40
HOME = "b" * 40


def store(root, path, data):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data), encoding="utf8")


def fixture(root, monkeypatch):
    records = {
        1: [make_record(rel="text_data_dict.json", path=["9", "1"], source_text="示例一", kind="text_data",
                        source_commit=SOURCE)],
        2: [make_record(rel="text_data_dict.json", path=["9", str(k)], source_text="示例二", kind="text_data",
                        source_commit=SOURCE) for k in (2, 3)],
        3: [make_record(rel="assets/home/example.json", path=["text_block_list", i, "text"],
                        source_text="示例三", kind="home", source_commit=SOURCE) for i in (0, 1)],
    }
    store(root, "work/merged/batch-00001.json", {"batch": 1, "status": "merged",
          "source_commit": SOURCE, "source_batch_ref": OLD, "entry_count": 1})
    for epoch, ref, b, s in (("old", OLD, 2, 1), ("home", HOME, 3, 0), ("home", HOME, 3, 1)):
        task = f"batch-{b:05d}-s{s:02d}"
        store(root, f"work/parallel/{epoch}/epoch.json", {
            "epoch": epoch, "source_commit": SOURCE, "source_queue_git_commit": ref, "task_size": 1,
            "first_parallel_batch": b, "queue_total_batches": b, "source_batch_pattern": scope.LEGACY_PATTERN})
        store(root, f"work/parallel/{epoch}/aggregated/b0000/{task}.json", {
            "epoch": epoch, "source_commit": SOURCE, "source_queue_git_commit": ref, "task_id": task,
            "entry_count": 1})
    def reader(_root, ref, path):
        b = int(path.removesuffix(".json").rsplit("-", 1)[1])
        assert ref == (OLD if b <= 2 else HOME)
        return {"batch": b, "source_commit": SOURCE, "entries": records[b]}
    monkeypatch.setattr(scope, "git_show_json", reader)
    return records


def test_legacy_and_exact_parallel_source_slices(tmp_path, monkeypatch):
    records = fixture(tmp_path, monkeypatch)
    rows = list(scope.iter_review_source_records(tmp_path, SOURCE))
    assert {(r.epoch, r.batch, r.shard, r.entry_index) for r in rows} == {
        ("legacy", 1, None, 0), ("old", 2, 1, 1), ("home", 3, 0, 0), ("home", 3, 1, 1)}
    assert len({r.record["uid"] for r in rows}) == 4
    assert len({r.record["source_fingerprint"] for r in rows if r.epoch == "home"}) == 1
    assert [r.source_queue_ref for r in scope.iter_review_source_records(tmp_path, SOURCE, allowed_batches={1})] == [OLD]
    records[3][0]["source_fingerprint"] = "mismatch"
    with pytest.raises(ValueError, match="fingerprint"):
        list(scope.iter_review_source_records(tmp_path, SOURCE, allowed_batches={3}))


def test_rejects_wrong_source_pin_and_cardinality(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch)
    path = "work/parallel/home/aggregated/b0000/batch-00003-s00.json"
    marker = json.loads((tmp_path / path).read_bytes())
    store(tmp_path, path, {**marker, "source_queue_git_commit": OLD})
    with pytest.raises(ValueError, match="pin disagrees"):
        list(scope.iter_review_source_records(tmp_path, SOURCE))
    store(tmp_path, path, {**marker, "entry_count": 2})
    with pytest.raises(ValueError, match="cardinality"):
        list(scope.iter_review_source_records(tmp_path, SOURCE))


def test_rejects_reused_global_batch_even_when_shards_differ(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch)
    store(tmp_path, "work/parallel/zzz/epoch.json", {"epoch":"zzz", "source_commit":SOURCE,
          "source_queue_git_commit": OLD, "task_size":1, "first_parallel_batch":2, "queue_total_batches":2,
          "source_batch_pattern": scope.LEGACY_PATTERN})
    store(tmp_path, "work/parallel/zzz/aggregated/b0000/batch-00002-s00.json", {"epoch":"zzz",
          "source_commit":SOURCE, "source_queue_git_commit":OLD, "task_id":"batch-00002-s00", "entry_count":1})
    with pytest.raises(ValueError, match="globally conflicting"):
        list(scope.iter_review_source_records(tmp_path,SOURCE))
