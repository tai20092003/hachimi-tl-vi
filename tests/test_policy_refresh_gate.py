from pathlib import Path
import json
import pytest
from scripts.policy_refresh_gate import refresh_mode

ROOT=Path(__file__).resolve().parents[1]


def state(tmp_path, *, pending=True, **overrides):
    p=tmp_path/"work/translation_review";p.mkdir(parents=True)
    plan={"status":"refresh_pending" if pending else "active","plan_id":"test-plan"}
    g={"enabled":True,"claims_allowed":not pending,"concurrent_translation_enabled":not pending,"review_worker_cap":0 if pending else 2,"active_plan_id":"test-plan"}
    g.update(overrides)
    (p/"active_plan.json").write_text(json.dumps(plan))
    (p.parent/"parallel_state.json").write_text(json.dumps({"translation_review_gate":g}))


@pytest.mark.parametrize("event",["push","workflow_dispatch","schedule"])
def test_pending_never_ordinary_sync_reopens(tmp_path,event):
    state(tmp_path)
    assert refresh_mode(tmp_path,event)=="defer_to_merger"
    assert refresh_mode(tmp_path,"merge")=="pending_merge"


@pytest.mark.parametrize("conclusion",["failure","cancelled","timed_out","startup_failure"])
def test_failed_merger_fallback_same_pending_guard(tmp_path,conclusion):
    state(tmp_path)
    assert refresh_mode(tmp_path,"workflow_run",conclusion)=="fallback_merge"


@pytest.mark.parametrize("conclusion",["success","skipped","","unknown"])
def test_no_fallback_for_other_workflow_conclusion(tmp_path,conclusion):
    state(tmp_path)
    assert refresh_mode(tmp_path,"workflow_run",conclusion)=="noop"


def test_active_plan_normal_sync_and_failed_merger_noop(tmp_path):
    state(tmp_path,pending=False)
    assert refresh_mode(tmp_path,"push")=="normal"
    assert refresh_mode(tmp_path,"merge")=="normal"
    assert refresh_mode(tmp_path,"workflow_run","failure")=="noop"


@pytest.mark.parametrize("override",[{"claims_allowed":True},{"concurrent_translation_enabled":True},{"review_worker_cap":2},{"review_worker_cap":False},{"active_plan_id":"different"},{"enabled":False}])
def test_inconsistent_pending_gate_fails_closed(tmp_path,override):
    state(tmp_path,**override)
    with pytest.raises(ValueError,match="Inconsistent"):
        refresh_mode(tmp_path,"push")
    with pytest.raises(ValueError,match="Inconsistent"):
        refresh_mode(tmp_path,"workflow_run","failure")


def test_workflow_routes_pending_to_native_merger_and_safe_fallback():
    sync=(ROOT/".github/workflows/sync-translation-review-plan.yml").read_text()
    merge=(ROOT/".github/workflows/merge-translation-review.yml").read_text()
    assert 'work/translation_review/active_plan.json' in merge.split("permissions:",1)[0]
    assert 'scripts/policy_refresh_gate.py' in merge and 'scripts/policy_refresh_gate.py' in sync
    assert 'github.event.workflow_run.head_repository.full_name == github.repository' in sync
    assert 'workflows: ["Merge translation review results"]' in sync
    assert sync.index('refresh_mode=$(python') < sync.index('leave gate closed') < sync.index('python -m pip install')
    a=sync.index('python scripts/merge_translation_review.py --repo-root .')
    b=sync.index('python scripts/build_translation_regression_memory.py --repo-root .')
    c=sync.index('tlvi --db /tmp/tlvi-policy-refresh-fallback.db validate')
    d=sync.index('python scripts/build_translation_review_plan.py --repo-root .')
    assert a<b<c<d
    assert 'git add localized_data index.json glossary/translation_regressions.generated.json' in sync
    assert 'Worker evidence changed during guarded fallback' in sync
    assert '"$refresh_mode" == "pending_merge"' in merge
    # Gating still happens after the native merger and full QA; no release run.
    assert merge.index('merge_with_quarantine\n') < merge.index('python scripts/build_translation_review_plan.py --repo-root .')
    assert 'publish_release' not in sync and 'publish_release' not in merge
