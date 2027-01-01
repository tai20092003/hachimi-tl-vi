from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from hachimi_tl_vi.ui_compact_scope import _COMPACT_LABELS, is_reviewed_compact_label
from hachimi_tl_vi.ui_fit import CAPTION_FILES, INTERFACE_FILES, UiFit

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def fit() -> UiFit:
    return UiFit(ROOT / "glossary")


@pytest.mark.parametrize("name", (*INTERFACE_FILES, *CAPTION_FILES))
def test_shipped_interface_text_fits(fit: UiFit, name: str) -> None:
    document = json.loads((ROOT / "localized_data" / name).read_text(encoding="utf-8"))
    problems = [f"{'/'.join(p)}: {t!r} is {why}" for p, t, why in fit.check_document(name, document)]
    assert not problems, "\n".join(problems[:20])


def test_width_uses_font_and_hides_markup(fit: UiFit) -> None:
    assert fit.width("iii") < fit.width("MMM")
    assert fit.width("Tốc độ") == pytest.approx(fit.width("<color=#ff911c>Tốc độ</color>"))
    assert fit.width("{0}") == pytest.approx(fit.width("00"))
    assert fit.width("a\\nabcdef") == pytest.approx(fit.width("abcdef"))
    assert fit.width("a\nabcdef") == pytest.approx(fit.width("abcdef"))
    # Precomposed and decomposed Vietnamese measure alike.
    assert fit.width("e\u0302\u0301") == pytest.approx(fit.width("e"))


def test_overlong_label_is_rejected_and_reviewed_name_is_capped(fit: UiFit) -> None:
    assert fit.check("localize_dict.json", ["Menu0004"], "Phòng trưng bày cúp của Trainer")
    path, reviewed = next(iter(fit.limits["reviewed_wide"]["localize_dict.json"].items()))
    assert reviewed > fit.limits["files"]["localize_dict.json"][path]
    assert fit.check("localize_dict.json", [path], "m" * 60)


def test_new_key_is_measured_from_its_source_and_stories_are_ignored(fit: UiFit) -> None:
    assert fit.check("localize_dict.json", ["NewKey"], "Danh sách phần thưởng", source_text="报酬") is not None
    assert fit.check("localize_dict.json", ["NewKey"], "Quà", source_text="报酬") is None
    assert fit.check("localize_dict.json", ["NewKey"], "Danh sách phần thưởng") is None
    assert fit.check("assets/story/data/00.json", ["title"], "x" * 500, source_text="短") is None


def test_skill_descriptions_are_measured_by_wrapped_lines(fit: UiFit) -> None:
    assert fit.wrapped_lines("một hai ba", 100) == 1
    assert fit.wrapped_lines("một hai ba", fit.width("một hai")) == 2
    assert fit.check("text_data_dict.json", ["48", "1"], "dài " * 60)


def test_compact_label_scope_is_exact() -> None:
    (path, (source_hash, target_hash, terms)) = next(
        (k, v) for k, v in _COMPACT_LABELS.items() if k[0] == "localize_dict.json"
    )
    document = json.loads((ROOT / "localized_data" / path[0]).read_text(encoding="utf-8"))
    target = document[path[1]]
    assert hashlib.sha256(target.encode()).hexdigest()[:24] == target_hash
    assert not is_reviewed_compact_label("khác", target, terms[0], source_path=path[0], json_path=[path[1]])


def test_every_compact_label_is_the_shipped_text() -> None:
    documents = {
        name: json.loads((ROOT / "localized_data" / name).read_text(encoding="utf-8")) for name in INTERFACE_FILES
    }
    for (name, *path), (_, target_hash, _) in _COMPACT_LABELS.items():
        node = documents[name]
        for key in path:
            node = node[key]
        assert hashlib.sha256(node.encode()).hexdigest()[:24] == target_hash, path


def test_guard_accepts_only_the_reviewed_compact_wording() -> None:
    guard = TranslationQualityGuard(ROOT / "glossary")
    where = {"source_path": "localize_dict.json", "json_path": ["Jobs600018"], "key": "Jobs600018"}
    assert guard.validate("未选择赛马娘", "Chưa chọn Uma nào", **where) == []
    assert guard.validate("未选择赛马娘", "Chưa có Uma", **where)
    assert guard.validate("未选择赛马娘", "Chưa chọn Uma nào", **{**where, "json_path": ["Other"], "key": "Other"})


def test_review_merge_honours_the_same_exact_scope() -> None:
    from scripts.merge_translation_review import _embedded_term_defer_reasons

    item = {
        "uid": "u", "source_path": "localize_dict.json", "json_path": ["Jobs600018"], "source_text": "未选择赛马娘",
        "community_terms": [{"id": "common.world.umamusume", "accepted": ["Mã Nương"], "require_accepted": True}],
    }
    decision = {"terminology_basis": "x"}
    assert _embedded_term_defer_reasons(item, "Chưa chọn Uma nào", decision) == []
    assert _embedded_term_defer_reasons(item, "Chưa có Uma", decision) == ["community_term_mismatch"]


@pytest.mark.parametrize("path,key,source,good,bad", [
    ("text_data_dict.json", ["10", "260"], "可于未购买重新获得因子通行证时使用。", "Dùng được khi chưa mua Thẻ nhận lại Spark.", "Dùng được khi chưa mua Vé nhận lại Spark."),
    ("localize_dict.json", ["Character0325"], "进入殿堂的赛马娘", "Veteran Umamusume", "Mã Nương vào Điện Danh Vọng"),
    ("localize_dict.json", ["SingleMode508070"], "未获得灵感", "Chưa nhận Inspiration", "Chưa có Skill Hint"),
])
def test_terms_resolved_with_the_fit_pass(path: str, key: list[str], source: str, good: str, bad: str) -> None:
    guard = TranslationQualityGuard(ROOT / "glossary")
    assert guard.validate(source, good, key=key[0], source_path=path, json_path=key) == []
    assert guard.validate(source, bad, key=key[0], source_path=path, json_path=key)


def test_captions_are_measured_by_rows(fit: UiFit) -> None:
    voice, commentary = "character_system_text_dict.json", "race_jikkyo_message_dict.json"
    assert fit.check(voice, ["1001", "90001"], "Chào buổi sáng!\r\nHôm nay cũng nhờ Trainer nhé.") is None
    assert fit.check(voice, ["1001", "90001"], "Chào buổi sáng! " * 12)
    assert fit.column_rows("a" * 30 + " " + "b" * 14, 45) == 1
    assert fit.column_rows("a" * 30 + " " + "b" * 15, 45) == 2
    assert fit.column_rows("%a_h_pop1", 16) == 1
    assert fit.check(commentary, ["1"], "một\nhai\nba\nbốn") is None
    assert fit.check(commentary, ["1"], "một\nhai\nba\nbốn\nnăm")
