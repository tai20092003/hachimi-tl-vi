from datetime import datetime, timezone
import json

import pytest

from scripts.build_progress_dashboard_v2 import _fully_covered_batches, translation
from scripts.source_wave_contract import actual_batch_sizes, append_wave_metadata

SOURCE = "a" * 40
OLD = {"source_total_entries": 1158825, "queued_entries": 131560, "deferred_entries": 1027265,
       "queue_total_batches": 1645, "batch_size": 80, "source_commit": SOURCE}
NOW = datetime(2026, 12, 28, tzinfo=timezone.utc)


def write(root, path, data):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data), encoding="utf8")


def test_sealed_partial_tails_and_new_global_allocation():
    assert actual_batch_sizes(OLD) is None
    pilot = append_wave_metadata(OLD, first_epoch="old", new_epoch="home", entry_count=8)
    assert "source_wave_spans" not in OLD
    spans = actual_batch_sizes(pilot)
    assert spans[1645] == 40 and spans[1646] == 8
    assert sum(spans.values()) == 131568 and pilot["deferred_entries"] == 1027257
    marker_tasks = {(1645, 0), (1645, 1), (1646, 0)}
    assert _fully_covered_batches(
        marker_tasks, queued=131568, batch_size=80, total_batches=1646, task_size=20,
        excluded=set(), sizes=spans,
    ) == {1645, 1646}
    whole_home = append_wave_metadata(OLD, first_epoch="old", new_epoch="home", entry_count=17818)
    home_sizes = actual_batch_sizes(whole_home)
    assert whole_home["queue_total_batches"] == 1868
    assert home_sizes[1645] == 40 and home_sizes[1868] == 58
    assert sum(home_sizes.values()) == 149378 and whole_home["deferred_entries"] == 1009447
    with pytest.raises(ValueError, match="distinct epoch"):
        append_wave_metadata(pilot, first_epoch="old", new_epoch="home", entry_count=1)
    with pytest.raises(ValueError, match="inside"):
        append_wave_metadata(pilot, first_epoch="old", new_epoch="story", entry_count=1027258)
    pilot["source_wave_spans"][1]["first_batch"] = 1645
    with pytest.raises(ValueError, match="overlap"):
        actual_batch_sizes(pilot)


def test_dashboard_counts_canonical_shards_without_phantom_40(tmp_path):
    progress = append_wave_metadata(OLD, first_epoch="old", new_epoch="home", entry_count=8)
    progress["translated_entries"] = 48
    write(tmp_path, "work/translation_progress.json", progress)
    write(tmp_path, "work/parallel_state.json", {"current_epoch_metadata": "work/parallel/home/epoch.json"})
    for epoch, first, last in (("old", 233, 1645), ("home", 1646, 1646)):
        write(tmp_path, f"work/parallel/{epoch}/epoch.json", {"epoch": epoch, "source_commit": SOURCE,
              "task_size": 20, "first_parallel_batch": first, "queue_total_batches": last})
    for epoch, task, count in (("old", "batch-01645-s00", 20), ("old", "batch-01645-s01", 20),
                                ("home", "batch-01646-s00", 8)):
        write(tmp_path, f"work/parallel/{epoch}/aggregated/b0016/{task}.json", {
            "epoch": epoch, "task_id": task, "source_commit": SOURCE, "entry_count": count})
    result = translation(tmp_path, NOW)
    assert result["translated_entries"] == 48
    assert result["batches_translated"] == 2
    assert result["remaining_queue_entries"] == 131520
    write(tmp_path, "work/parallel/home/aggregated/b0016/batch-01646-s00.json", {
        "epoch": "home", "task_id": "batch-01646-s00", "source_commit": SOURCE, "entry_count": 9})
    with pytest.raises(ValueError, match="wave/size"):
        translation(tmp_path, NOW)
