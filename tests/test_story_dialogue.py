"""Home and story dialogue: term scope, free line breaks, staging and wave opening."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from hachimi_tl_vi.ui_fit import UiFit
from scripts import aggregate_parallel_results as aggregator
from scripts import promote_deferred_wave as wave
from scripts.build_progress_dashboard_v2 import _batch_entry_count
from scripts.sync_hachimi_source import collect, write_batches

ROOT = Path(__file__).resolve().parents[1]
HOME = "assets/home/data/00000/02/hometimeline_00000_02_1001001.json"
TEXT = ["text_block_list", 0, "text"]


@pytest.fixture(scope="module")
def guard() -> TranslationQualityGuard:
    return TranslationQualityGuard(ROOT / "glossary")


@pytest.mark.parametrize("source, target", [
    ("肚子的力量！", "Sức mạnh từ bụng!"),
    ("今天很有干劲呢！", "Hôm nay hăng hái ghê!"),
    ("一起看棒球比赛吧", "Cùng xem trận bóng chày nhé"),
    ("那条领带上的宝石真漂亮", "Viên đá quý trên cà vạt đẹp quá"),
    ("可爱度1.4亿分！", "Dễ thương 140 triệu điểm!"),
    ("真的太莫名其妙了！", "Vô lý hết sức!"),
    ("小栗帽，吃饭了。", "Oguri, ăn cơm thôi."),
    ("Shiraoki是啥啊？\r\n（Shiraoki：1951年出生的牝马，特别周的外高祖母）", "Shiraoki là gì vậy?"),
    ("『阪神赛马娘S』我输给你了", "『Hanshin Uma Musume Stakes』 tôi đã thua cậu"),
])
def test_everyday_words_are_free_in_dialogue_only(guard, source, target) -> None:
    assert guard.validate(source, target, source_path=HOME, json_path=TEXT) == []
    assert guard.validate(source, target, source_path="localize_dict.json", json_path=["Race0001"], key="Race0001")


@pytest.mark.parametrize("source, target", [
    ("训练员，早安！", "Huấn luyện viên, chào buổi sáng!"),
    ("我想成为最强的赛马娘", "Tôi muốn thành cô gái mạnh nhất"),
    ("小栗帽，吃饭了。", "Này, ăn cơm thôi."),
    ("还有3分钟。", "Còn 5 phút."),
    ("发动「优等生」！", "Dùng chiêu vào cua!"),
])
def test_names_numbers_and_quoted_skills_stay_locked(guard, source, target) -> None:
    assert guard.validate(source, target, source_path=HOME, json_path=TEXT)


def test_shared_name_plate_may_use_short_names(guard) -> None:
    plate = {"source_path": HOME, "json_path": ["text_block_list", 0, "name"]}
    assert guard.validate("东商变革&川上公主", "Sweep & Kawakami", **plate) == []
    assert guard.validate("川上公主", "Kawakami", **plate)


def test_dialogue_chooses_its_own_line_breaks_within_three_rows() -> None:
    assert structural_qa("一行", "một\nhai\nba", source_path=HOME, json_path=TEXT)["passed"]
    assert not structural_qa("一行", "1\n2\n3\n4", source_path=HOME, json_path=TEXT)["passed"]
    assert not structural_qa("一行", "một\nhai", source_path=HOME, json_path=["text_block_list", 0, "name"])["passed"]
    assert not structural_qa("一行", "một\nhai", source_path="localize_dict.json", json_path=["A"])["passed"]


def test_dialogue_rows_fit_the_box() -> None:
    fit = UiFit(ROOT / "glossary")
    assert fit.check(HOME, TEXT, "Chào buổi sáng, Trainer!\nHôm nay mình chạy tiếp nhé.") is None
    assert fit.check(HOME, TEXT, "Câu này dài hơn khung thoại rất nhiều nên phải xuống dòng")
    assert fit.check(HOME, TEXT, "1\n2\n3\n4")


def test_main_story_box_is_wide_and_two_rows() -> None:
    fit = UiFit(ROOT / "glossary")
    main = "assets/story/data/02/0001/storytimeline_020001021.json"
    line = "Cậu bình tĩnh được sao khi cả đội sắp biến mất vậy hả!?"
    assert fit.check(main, TEXT, f"{line}\n{line}") is None
    assert fit.check(HOME, TEXT, line) and fit.check(main, TEXT, "1\n2\n3")
    choice = ["text_block_list", 0, "choice_data_list", 1]
    assert fit.check(main, choice, "Em cứ bình tĩnh đã nào") is None and fit.check(main, choice, line)
    assert fit.check(main, ["title"], line)
    assert structural_qa("队伍<天狼星>集合", "Đội ＜Sirius＞ tập hợp", source_path=main, json_path=TEXT)["passed"]
    assert not structural_qa("<username>，早", "Chào buổi sáng", source_path=main, json_path=TEXT)["passed"]


def test_shipped_dialogue_is_complete_and_fits() -> None:
    fit = UiFit(ROOT / "glossary")
    for name in fit.dialogue_files(ROOT / "localized_data"):
        document = json.loads((ROOT / "localized_data" / name).read_text(encoding="utf-8"))
        assert list(fit.check_document(name, document)) == [], name
        for block in document["text_block_list"]:
            speaker = block.get("name") or ""
            assert not any("\u4e00" <= char <= "\u9fff" for char in speaker + (block.get("text") or "")), name


def test_untranslated_highlights_are_emptied() -> None:
    document = {"text_block_list": [{"text": "Chào mừng đến Winning Live!", "color_text_info_list": ["胜者舞台", "Winning Live"]}, {"text": "A"}]}
    aggregator.clear_untranslated_highlights(document)
    assert document["text_block_list"][0]["color_text_info_list"] == ["", "Winning Live"]


def upstream(root: Path) -> Path:
    data = root / "upstream/localized_data"
    for name, count in (("home/data/00000/01/a", 2), ("home/data/00000/01/b", 2), ("story/data/04/c", 1)):
        path = data / f"assets/{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        blocks = [{"name": "特别周", "text": "文本" + "甲乙"[index]} for index in range(count)]
        path.write_text(json.dumps({"no_wrap": True, "text_block_list": blocks}, ensure_ascii=False), encoding="utf-8")
    (data / "localize_dict.json").write_text(json.dumps({"1": "开始"}, ensure_ascii=False), encoding="utf-8")
    return root / "upstream"


def open_wave(tmp_path: Path, max_entries: int) -> tuple[dict, Path, dict]:
    source, queue = upstream(tmp_path), tmp_path / "queue"
    records, counts = collect(source, "abc")
    write_batches(records, queue / wave.BATCHES, 4, "abc", counts)
    epoch = {"epoch": "e1", "source_commit": "abc", "source_queue_git_commit": "q1", "source_batch_size": 4,
             "task_size": 2, "queue_total_batches": 1, "first_parallel_batch": 1, "legacy_completed_batches": [],
             "source_batch_pattern": "work/source_batches/batch-{batch:05d}.json", "roots": {"claims": ""}}
    return wave.write_queue(queue, source, epoch, max_entries), queue, epoch


def test_wave_takes_whole_files_in_order_and_keeps_old_batches(tmp_path: Path) -> None:
    summary, queue, _ = open_wave(tmp_path, 9)
    assert summary["wave_by_kind"] == {"home": 8} and summary["deferred_entries"] == 2
    assert summary["first_batch"] == 2 and summary["queue_total_batches"] == 3 and summary["short_batches"] == {"1": 1}
    assert [e["source_path"][-6:] for e in wave.load(queue / wave.BATCHES / "batch-00002.json")["entries"]] == ["a.json"] * 4
    assert sorted(p.name for p in (queue / wave.TEMPLATES).rglob("*.json")) == ["a.json", "b.json"]
    assert _batch_entry_count(1, 9, 4, 3, summary["short_batches"]) == 1 and _batch_entry_count(2, 9, 4, 3, {}) == 4


def test_wave_refuses_another_source(tmp_path: Path) -> None:
    source = upstream(tmp_path)
    records, _ = collect(source, "abc")
    with pytest.raises(SystemExit, match="not the pinned source"):
        wave.select_wave(records, {records[0]["uid"]: "other"}, 10)


def test_epoch_step_updates_progress(tmp_path: Path) -> None:
    summary, _, epoch = open_wave(tmp_path, 9)
    repo = tmp_path / "repo"
    wave.dump(repo / "work/parallel/e1/epoch.json", epoch)
    wave.dump(repo / "work/parallel_state.json", {"current_epoch": "e1", "current_epoch_metadata": "work/parallel/e1/epoch.json"})
    wave.dump(repo / "work/translation_progress.json", {"source_total_entries": 11, "queued_source_chars": 2})
    opened = wave.write_epoch(repo, summary, "q2", "e2")
    assert opened["extends_epoch"] == "e1" and opened["first_parallel_batch"] == 2 and opened["source_queue_git_commit"] == "q2"
    progress = wave.load(repo / "work/translation_progress.json")
    assert (progress["queued_entries"], progress["deferred_entries"], progress["queue_total_batches"]) == (9, 2, 3)
    assert wave.load(repo / "work/parallel_state.json")["current_epoch"] == "e2"


def test_half_translated_file_is_staged_not_shipped(tmp_path: Path, monkeypatch) -> None:
    summary, queue, epoch = open_wave(tmp_path, 9)
    epoch.update(epoch="e2", first_parallel_batch=2)
    repo = tmp_path / "repo"
    root = repo / "work/parallel/e2"
    wave.dump(root / "epoch.json", epoch)
    monkeypatch.setattr(aggregator, "git_show_json", lambda _root, _ref, path: wave.load(queue / path))

    def finish(shard: int) -> None:
        task, start = f"batch-00002-s{shard:02d}", shard * 2
        base = {"epoch": "e2", "task_id": task, "batch": 2, "shard": shard, "source_commit": "abc",
                "source_queue_git_commit": "q1", "worker_id": "w"}
        rows = wave.load(queue / wave.BATCHES / "batch-00002.json")["entries"][start:start + 2]
        entries = [{**row, "entry_index": start + i, "target_text": "Special Week", "reviewed": True} for i, row in enumerate(rows)]
        wave.dump(root / f"results/b0000/{task}.json", {**base, "status": "complete", "shard_start": start,
                  "shard_end_exclusive": start + 2, "translated_count": 2, "entries": entries})
        wave.dump(root / f"completed/b0000/{task}.json", {**base, "qa_passed": True, "entry_count": 2, "completed_at": "2027-01-01T00:01:00Z"})
        wave.dump(root / f"claims/b0000/{task}.json", {**base, "status": "complete", "claimed_at": "2027-01-01T00:00:00Z", "lease_expires_at": "2027-01-01T00:30:00Z"})

    shipped = repo / "localized_data/assets/home/data/00000/01/a.json"
    staged = repo / "work/asset_staging/assets/home/data/00000/01/a.json"
    finish(0)
    report = aggregator.aggregate(repo)
    assert report["aggregated_entries"] == 2 and report["assets_staged"] == 1
    assert staged.exists() and not shipped.exists() and len(wave.load(staged)["pending"]) == 2
    finish(1)
    report = aggregator.aggregate(repo)
    assert report["assets_completed"] == 1 and not staged.exists()
    assert wave.load(shipped) == {"no_wrap": True, "text_block_list": [{"name": "Special Week", "text": "Special Week"}] * 2}
    assert summary["wave_files"] == 2
