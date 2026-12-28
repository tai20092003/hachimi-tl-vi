from __future__ import annotations
import json
from pathlib import Path
import pytest
from scripts.repair_translation_review_progress import migrate

ROOT = Path(__file__).resolve().parents[1]


def _fixture(tmp_path):
    p=tmp_path/"work/translation_review/context_hash_semantics_v2.json";p.parent.mkdir(parents=True)
    p.write_text(json.dumps({"schema_version":1,"migration":"global-context-v2-item-effective-terminology","context_snapshot_sha256":"a"*64,"migrated_resolved_entries":6047}),encoding="utf8")
    review=p.parent/"reviewed_index.json";review.write_text('{"entries":{"existing":{"text":"not touched"}}}',encoding="utf8")
    return p,review


def test_completed_migration_is_noop_after_later_source_evolution(tmp_path):
    marker,review=_fixture(tmp_path);before=(marker.read_bytes(),review.read_bytes())
    info=migrate(tmp_path)
    assert info["marker_verified"] and not info["source_changed"] and info["migrated_resolved_entries"]==0
    assert (marker.read_bytes(),review.read_bytes())==before


def test_bad_completed_marker_not_silently_accepted(tmp_path):
    marker,review=_fixture(tmp_path);marker.write_text('{"migration":"other"}',encoding="utf8")
    with pytest.raises(RuntimeError,match="invalid completed"):
        migrate(tmp_path)


def test_regressed_term_semantics_not_silently_accepted(tmp_path,monkeypatch):
    from scripts import translation_review_common
    marker,review=_fixture(tmp_path);before=review.read_bytes()
    monkeypatch.setattr(translation_review_common,"item_scoped_policy_hash",lambda _:"wrong")
    with pytest.raises(RuntimeError,match="regressed effective term hash"):
        migrate(tmp_path)
    assert review.read_bytes()==before


def test_completed_migration_verifies_current_exact_scope_digest(tmp_path,monkeypatch):
    from scripts import translation_review_common
    marker,review=_fixture(tmp_path)
    before=(marker.read_bytes(),review.read_bytes())
    term=tmp_path/'glossary/term_registry.json';term.parent.mkdir()
    term.write_text(json.dumps({"terms":[{"id":"all","target_vi":"term","locked":True}]}))
    scope=tmp_path/'src/hachimi_tl_vi/item_alias_scope.py';scope.parent.mkdir(parents=True)
    scope.write_bytes(b'guard = "exact"\r\n')
    baseline=translation_review_common.item_scoped_policy_hash(tmp_path)
    assert migrate(tmp_path)["marker_verified"]
    scope.write_bytes(b'guard = "exact"\n')
    assert translation_review_common.item_scoped_policy_hash(tmp_path)==baseline
    assert migrate(tmp_path)["marker_verified"]
    # Stale effective hash cannot conceal an altered exact guard registration.
    scope.write_bytes(b'guard = "different"\n')
    assert translation_review_common.item_scoped_policy_hash(tmp_path)!=baseline
    assert migrate(tmp_path)["marker_verified"]
    monkeypatch.setattr(translation_review_common,"item_scoped_policy_hash",lambda _:baseline)
    with pytest.raises(RuntimeError,match="regressed effective term hash"):
        migrate(tmp_path)
    assert (marker.read_bytes(),review.read_bytes())==before


def test_completed_migration_rejects_ignored_unscoped_term_with_guard(tmp_path,monkeypatch):
    from scripts import translation_review_common
    marker,review=_fixture(tmp_path)
    term=tmp_path/'glossary/term_registry.json';term.parent.mkdir()
    term.write_text(json.dumps({"terms":[{"id":"unscoped","target_vi":"term","locked":True}]}))
    scope=tmp_path/'src/hachimi_tl_vi/numeric_unit_identity.py';scope.parent.mkdir(parents=True)
    scope.write_bytes(b'guard = True\n')
    assert migrate(tmp_path)["marker_verified"]
    baseline=translation_review_common.item_scoped_policy_hash(tmp_path)
    term.write_text(json.dumps({"terms":[{"id":"unscoped","target_vi":"updated","locked":True}]}))
    assert translation_review_common.item_scoped_policy_hash(tmp_path)!=baseline
    monkeypatch.setattr(translation_review_common,"item_scoped_policy_hash",lambda _:baseline)
    with pytest.raises(RuntimeError,match="regressed effective term hash"):
        migrate(tmp_path)



@pytest.mark.parametrize("name",["update-progress-dashboard.yml","sync-root-readme-progress.yml"])
def test_dashboard_sparse_checkout_covers_runtime_helpers_and_admission_metadata(name):
    workflow=(ROOT/".github/workflows"/name).read_text(encoding="utf8")
    sparse=workflow.split("sparse-checkout: |",1)[1].split("- uses: actions/setup-python",1)[0]
    for path in ("scripts/source_queue_recovery.py","scripts/parallel_completion_admission.py","scripts/reviewed_external_import.py","scripts/review_partial_admission.py","work/source_queue_recovery.json","work/external_import_policy.json"):
        assert path in sparse and f'"{path}"' in workflow
    assert '"!work/parallel/*/claims/**"' in workflow and '"!work/parallel/*/results/**"' in workflow
