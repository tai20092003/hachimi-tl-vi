import hashlib
import json
import os
from pathlib import Path
import subprocess

import pytest

from hachimi_tl_vi.item_alias_scope import _VERIFIED_PROSE_ALIAS_SPANS, verified_item_alias_spans
from hachimi_tl_vi.translation_guard import TranslationQualityGuard

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/verified_prose_alias_source_metadata.json").read_bytes())


def test_every_prose_receipt_is_bound_to_one_pinned_entry():
    rows = FIXTURE["rows"]
    assert len(rows) == len({r["uid"] for r in rows}) == len(_VERIFIED_PROSE_ALIAS_SPANS)
    for row in rows:
        fingerprint, spans = _VERIFIED_PROSE_ALIAS_SPANS[(row["source_path"], *row["json_path"])]
        assert fingerprint == row["source_fingerprint"] and spans
        for _, rule_ids in spans:
            assert rule_ids
            for rule_id in rule_ids:
                assert not verified_item_alias_spans(
                    "unrelated", rule_id, source_path=row["source_path"], json_path=row["json_path"]
                )


def test_pinned_sources_match_only_their_declared_spans():
    git_dir = os.environ.get("HACHIMI_PINNED_SOURCE_REPO", str(ROOT))
    ref = FIXTURE["source_ref"]
    batches = {}
    for row in FIXTURE["rows"]:
        number = row["batch"]
        if number not in batches:
            try:
                raw = subprocess.check_output(
                    ["git", "-C", git_dir, "--no-lazy-fetch", "show", f"{ref}:work/source_batches/batch-{number:05d}.json"],
                    stderr=subprocess.DEVNULL,
                )
            except (OSError, subprocess.CalledProcessError):
                pytest.skip("exact pinned queue object not present in this checkout")
            batches[number] = {e["uid"]: e for e in json.loads(raw)["entries"]}
        source = batches[number][row["uid"]]["source_text"]
        assert hashlib.sha256(source.encode()).hexdigest() == row["source_fingerprint"]
        scope = {"source_path": row["source_path"], "json_path": row["json_path"]}
        for span, rule_ids in _VERIFIED_PROSE_ALIAS_SPANS[(row["source_path"], *row["json_path"])][1]:
            assert source.count(span) == 1
            for rule_id in rule_ids:
                assert span in verified_item_alias_spans(source, rule_id, **scope)
                assert span not in verified_item_alias_spans(source + "。", rule_id, **scope)
                assert span not in verified_item_alias_spans(source, rule_id, source_path="unrelated.json", json_path=row["json_path"])


def test_quoted_reviewed_skill_title_does_not_unlock_the_banned_stat_label():
    guard = TranslationQualityGuard(ROOT / "glossary")
    source = "耐力提升 ,\\n能获得「比赛之精髓・体」技能折扣的因子"
    good = "Tăng Stamina,\\nSpark giúp giảm giá Skill 「Tinh túy cuộc đua・Thể lực」"
    scope = dict(key="172", source_path="text_data_dict.json", json_path=["172", "0"])
    assert "community_forbidden:common.stat.stamina" not in guard.validate(source, good, **scope)
    # The label itself, an unquoted title and a title absent from the source stay blocked.
    for bad_source, bad in (
        (source, good.replace("Tăng Stamina", "Tăng Thể lực")),
        (source, good.replace("「", "").replace("」", "")),
        ("耐力提升", good),
    ):
        assert "community_forbidden:common.stat.stamina" in guard.validate(bad_source, bad, **scope)
