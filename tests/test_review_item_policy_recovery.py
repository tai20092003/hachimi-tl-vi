import json

from scripts.merge_translation_review import merge
from scripts.translation_review_common import (
    batch_item_contexts_unchanged,
    context_snapshot_hash,
    item_scoped_policy_hash,
    text_fingerprint,
)


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def test_global_context_same_on_lf_crlf_checkout(tmp_path):
    path = tmp_path / "GAME_CONTEXT.md"
    path.write_bytes(b"policy\nsecond line\n")
    original = context_snapshot_hash(tmp_path)
    path.write_bytes(b"policy\r\nsecond line\r\n")
    assert context_snapshot_hash(tmp_path) == original
    path.write_bytes(b"policy\nactual semantic change\n")
    assert context_snapshot_hash(tmp_path) != original


def _fixture(tmp_path, *, changed_source=False):
    old_hash = item_scoped_policy_hash(tmp_path)
    context_hash = context_snapshot_hash(tmp_path)
    plan_id, batch_id, claim_id = "p3-test", "p3-test-b0001", "c1"
    current, source = "Con mèo", "猫"
    item = {
        "uid": "zhcn:cat",
        "source_text": source,
        "source_fingerprint": text_fingerprint(source),
        "source_path": "localize_dict.json",
        "json_path": ["Cat"],
        "key": "Cat",
        "current_text": current,
        "current_fingerprint": text_fingerprint(current),
        "item_context_sha256": None,
        "locked_terms": [],
        "community_terms": [],
    }
    batch_rel = f"work/translation_review/batches/{plan_id}/{batch_id}.json"
    batch = {"plan_id": plan_id, "batch_id": batch_id, "items": [item]}
    _write(tmp_path / batch_rel, batch)
    _write(tmp_path / "work/translation_review/plans" / f"{plan_id}.json", {
        "plan_id": plan_id, "policy_version": 3,
        "context_snapshot_sha256": context_hash,
        "item_scoped_policy_sha256": old_hash,
        "batches": [{"batch_id": batch_id, "batch_path": batch_rel}],
    })
    _write(tmp_path / "localized_data/localize_dict.json", {"Cat": current})
    marker = {"plan_id": plan_id, "batch_id": batch_id, "claim_id": claim_id, "worker_id": "reviewer-original"}
    result_rel = f"work/translation_review/results/{batch_id}/{claim_id}.json"
    _write(tmp_path / result_rel, {**marker, "decisions": [{
        "uid": item["uid"], "current_fingerprint": item["current_fingerprint"],
        "action": "revise", "proposed_text": "Mèo", "reason": "Natural UI label.",
        "confidence": "high",
    }]})
    _write(tmp_path / "work/translation_review/completions" / batch_id / f"{claim_id}.json", {
        **marker, "result_path": result_rel,
    })
    _write(tmp_path / "glossary/ui_community_terms.json", {"terms": [{
        "id": "new.item.rule",
        "source_aliases": [source if changed_source else "犬"],
        "preferred": "Mèo" if changed_source else "Chó",
        "accepted": ["Mèo" if changed_source else "Chó"],
        "match_mode": "exact",
        "invalidation_scope": "item",
    }]})
    assert item_scoped_policy_hash(tmp_path) != old_hash
    return batch


def test_unrelated_policy_change_revalidates_original_worker_result(tmp_path):
    batch = _fixture(tmp_path)
    assert batch_item_contexts_unchanged(tmp_path, batch)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 1
    assert report["revalidated_item_policy_batches"] == [batch["batch_id"]]
    index = json.loads((tmp_path / "work/translation_review/reviewed_index.json").read_text(encoding="utf-8"))
    assert index["entries"]["zhcn:cat"]["plan_id"] == batch["plan_id"]
    assert json.loads((tmp_path / "localized_data/localize_dict.json").read_text(encoding="utf-8"))["Cat"] == "Mèo"


def test_changed_matching_policy_fails_closed_and_preserves_original(tmp_path):
    batch = _fixture(tmp_path, changed_source=True)
    assert not batch_item_contexts_unchanged(tmp_path, batch)
    report = merge(tmp_path)
    assert report["counts"]["revise"] == 0
    assert report["superseded_batches"] == [{"batch_id": batch["batch_id"], "reason": "item_scoped_policy_changed"}]
    assert json.loads((tmp_path / "localized_data/localize_dict.json").read_text(encoding="utf-8"))["Cat"] == "Con mèo"
    assert (tmp_path/"work/translation_review/completions"/batch["batch_id"]/"c1.json").is_file()


def test_missing_or_tampered_item_evidence_fails_closed(tmp_path):
    batch = _fixture(tmp_path)
    batch["items"][0].pop("item_context_sha256")
    assert not batch_item_contexts_unchanged(tmp_path, batch)
    batch["items"][0]["item_context_sha256"] = None
    batch["items"][0]["source_text"] = "犬"
    assert not batch_item_contexts_unchanged(tmp_path, batch)
