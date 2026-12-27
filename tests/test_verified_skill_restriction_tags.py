from pathlib import Path
import hashlib
import json

from hachimi_tl_vi.parallel import structural_qa
from hachimi_tl_vi.skill_restriction_tags import verified_skill_restriction_tag
from hachimi_tl_vi.translation_guard import TranslationQualityGuard
from scripts.translation_review_common import semantic_guard_flags

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/verified_skill_restriction_tags.json").read_bytes())
ROWS = FIXTURE["rows"]


def _context(row):
    return dict(source_path="text_data_dict.json", json_path=row["json_path"])


def test_all_75_pinned_descriptions_require_exact_24_typed_display_forms():
    assert FIXTURE["source_pin"] == "e7776e4e30a54a2cbc8cd85cf8a59684d70523ee"
    assert len(ROWS) == len({r["json_path"][1] for r in ROWS}) == 75
    assert len({r["source_tag"] for r in ROWS}) == 24
    for row in ROWS:
        source = row["source_text"]
        raw, translated = row["source_tag"], row["target_tag"]
        assert hashlib.sha256(source.encode()).hexdigest() == row["source_fingerprint"]
        assert source.endswith(raw)
        assert verified_skill_restriction_tag(source, **_context(row)) == (raw, translated)
        body = source.removesuffix(raw)
        assert structural_qa(source, body + translated, **_context(row))["passed"], row["json_path"]
        for wrong in (
            body, body + raw, body + "<Wrong Style>",
            body + translated + translated,
            body + translated.replace("<", "＜").replace(">", "＞"),
            translated + body,
            body + "<color=red>" + translated + "</color>",
        ):
            assert not structural_qa(source, wrong, **_context(row))["passed"], row["json_path"]
        for different_separator in (translated.replace("·", "/"), translated.replace("/", "·")):
            if different_separator != translated:
                assert not structural_qa(source, body + different_separator, **_context(row))["passed"]


def test_scope_is_exact_complete_source_and_key_and_normal_markup_stays_strict():
    row = next(r for r in ROWS if r["json_path"][1] == "100402121")
    source = row["source_text"]
    target = source.replace(row["source_tag"], row["target_tag"])
    for wrong_scope in (
        {},
        dict(source_path="text_data_dict.json", json_path=["47", "100402121"]),
        dict(source_path="text_data_dict.json", json_path=["48", "999"]),
        dict(source_path="other.json", json_path=row["json_path"]),
    ):
        assert verified_skill_restriction_tag(source, **wrong_scope) is None
        assert not structural_qa(source, target, **wrong_scope)["passed"]
    assert verified_skill_restriction_tag(source + "!", **_context(row)) is None
    assert not structural_qa(source + "!", target + "!", **_context(row))["passed"]
    genuine = "<color=#ff911c>{0}</color>\n<b>内容</b>"
    valid = "<color=#ff911c>{0}</color>\n<b>Nội dung</b>"
    assert structural_qa(genuine, valid, **_context(row))["passed"]
    assert not structural_qa(genuine, valid.replace("ff911c", "ffffff"), **_context(row))["passed"]
    assert not structural_qa(genuine, valid.replace("{0}", ""), **_context(row))["passed"]
    assert not structural_qa(genuine, valid.replace("</b>", ""), **_context(row))["passed"]
    assert not structural_qa(source, target + "{0}", **_context(row))["passed"]
    assert not structural_qa(source, target.replace("\n", " "), **_context(row))["passed"]


def test_actual_uphill_description_passes_native_and_semantic_quality_gate():
    row = next(r for r in ROWS if r["json_path"][1] == "100402121")
    target = "Khi lên dốc, hồi phục rất ít Stamina\nvà lao lên trước<Front Runner·Mile>"
    source = row["source_text"]
    assert structural_qa(source, target, **_context(row))["passed"]
    assert not TranslationQualityGuard(ROOT / "glossary").validate(source, target, **_context(row))
    assert not semantic_guard_flags(source, target, **_context(row))


def test_actual_aggregation_entrypoint_keeps_typed_description_fail_closed():
    from scripts.aggregate_parallel_results import validate_result
    row = next(r for r in ROWS if r["json_path"][1] == "100402121")
    source = dict(uid=row["uid"], kind="text_data", source_path="text_data_dict.json",
                  json_path=row["json_path"], source_text=row["source_text"],
                  source_fingerprint=row["source_fingerprint"])
    epoch = dict(epoch="zhcn-test", source_commit="67f8551f77807292cebd2b20b2c752b652393835",
                 source_queue_git_commit=FIXTURE["source_pin"], task_size=20)
    shared = dict(epoch=epoch["epoch"], task_id="batch-00920-s00",
                  source_commit=epoch["source_commit"], source_queue_git_commit=epoch["source_queue_git_commit"])
    batch = dict(batch=920, source_commit=epoch["source_commit"], entries=[source])
    marker = dict(shared, qa_passed=True, entry_count=1)
    target = "Khi lên dốc, hồi phục rất ít Stamina\nvà lao lên trước<Front Runner·Mile>"
    entry = dict(source, entry_index=0, target_text=target, reviewed=True)
    result = dict(shared, status="complete", batch=920, shard=0, shard_start=0,
                  shard_end_exclusive=1, translated_count=1, entries=[entry])
    guard = TranslationQualityGuard(ROOT / "glossary")
    operations, errors = validate_result(epoch=epoch,marker=marker,result=result,source_batch=batch,quality_guard=guard)
    assert len(operations)==1 and not errors
    for wrong in (target.replace("Front Runner","End Closer"),target.replace("<Front Runner·Mile>",""),target+"<color=red>"):
        entry["target_text"]=wrong
        _, errors=validate_result(epoch=epoch,marker=marker,result=result,source_batch=batch,quality_guard=guard)
        assert any("structural QA failed" in error for error in errors), errors
