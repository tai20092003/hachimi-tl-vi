from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

import pytest

from scripts.aggregate_publish_guard import integration_deferral, publication_blockers


PREFIX = "work/parallel/zhcn-test"
GROUP = "b0002"
ONE = "batch-00250-s00.json"
TWO = "batch-00250-s01.json"
SELECTED = f"{PREFIX}/completed/{GROUP}/{ONE}"
OTHER = f"{PREFIX}/completed/{GROUP}/{TWO}"


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def write(root, path, value):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value, encoding="utf-8")


def commit(root, message, changes):
    for path, value in changes.items():
        if value is None:
            (root / path).unlink()
        else:
            write(root, path, value)
    git(root, "add", "-A")
    git(root, "commit", "-m", message)
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def graph(tmp_path):
    git(tmp_path, "init")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    initial = {"README.md": "base", "localized_data/text_data_dict.json": "{}",
               "glossary/term_registry.json": "{}", "work/parallel_state.json": "{}",
               f"{PREFIX}/epoch.json": "{}", SELECTED: "complete",
               f"{PREFIX}/results/{GROUP}/{ONE}": "result",
               f"{PREFIX}/claims/{GROUP}/{ONE}": "claim"}
    base = commit(tmp_path, "base", initial)
    candidate = commit(tmp_path, "validated output", {
        "localized_data/text_data_dict.json": '{"new": "target"}',
        f"{PREFIX}/aggregated/{GROUP}/{ONE}": "aggregate",
    })
    git(tmp_path, "checkout", "--detach", base)
    return tmp_path, base, candidate


def test_unrelated_task_and_review_churn_can_rebase_without_dropping_evidence(graph):
    root, base, candidate = graph
    remote = commit(root, "unrelated checkpoint/completion", {
        OTHER: "other completion",
        f"{PREFIX}/results/{GROUP}/{TWO}": "other result",
        "work/translation_review/claims/plan-b0001.json": "live review",
        "work/translation_review/results/plan-b0001/claim.json": "partial review",
        "work/translation_review/completions/plan-b0001/claim.json": "review completion",
        "README.md": "different progress",
    })
    assert publication_blockers(root, base, candidate, remote) == []
    git(root, "checkout", "--detach", candidate)
    git(root, "rebase", remote)
    for path in [OTHER, f"{PREFIX}/results/{GROUP}/{TWO}",
                 "work/translation_review/results/plan-b0001/claim.json"]:
        assert (root / path).read_text()
    assert (root / f"{PREFIX}/aggregated/{GROUP}/{ONE}").read_text() == "aggregate"
    git(root, "merge-base", "--is-ancestor", remote, "HEAD")


@pytest.mark.parametrize("kind", ["claims", "results", "completed"])
def test_selected_input_change_forces_native_recompute_even_without_merge_conflict(graph, kind):
    root, base, candidate = graph
    path = f"{PREFIX}/{kind}/{GROUP}/{ONE}"
    remote = commit(root, "selected task changed after validation", {path: "modified"})
    assert publication_blockers(root, base, candidate, remote) == [
        "selected aggregate task evidence changed: " + path,
    ]


def test_duplicate_selected_task_in_wrong_group_is_not_unrelated(graph):
    root, base, candidate = graph
    path = f"{PREFIX}/completed/b0099/{ONE}"
    remote = commit(root, "duplicate task group", {path: "shadow"})
    assert publication_blockers(root, base, candidate, remote) == [
        "selected aggregate task evidence changed: " + path,
    ]


def test_selected_deleted_input_detected(graph):
    root, base, candidate = graph
    remote = commit(root, "completion removed", {SELECTED: None})
    assert publication_blockers(root, base, candidate, remote) == [
        "selected aggregate task evidence changed: " + SELECTED,
    ]


@pytest.mark.parametrize("path", [
    "localized_data/text_data_dict.json", "glossary/term_registry.json",
    "glossary/translation_regressions.generated.json", "glossary/ui_overrides.json",
    "src/hachimi_tl_vi/translation_guard.py", "scripts/aggregate_parallel_results.py",
    "work/translation_review/active_plan.json", "work/translation_review/reviewed_index.json",
    "work/parallel_state.json", f"{PREFIX}/epoch.json",
    f"{PREFIX}/aggregated/{GROUP}/{TWO}", "work/external_import_policy.json",
    "work/source_queue_recovery.json", "work/orchestration/maintenance_claim.json",
    "work/parallel/zhcn-test/claims/README.md", "index.json", "localized_data/info.json",
])
def test_protected_validation_inputs_never_rebase_from_stale_base(graph, path):
    root, base, candidate = graph
    remote = commit(root, "disjoint but protected", {path: "changed"})
    assert publication_blockers(root, base, candidate, remote) == [
        "validation-sensitive path changed: " + path,
    ]


def test_invalid_completion_requeue_also_binds_original_result_and_claim(graph):
    root, base, _ = graph
    candidate = commit(root, "quarantine and requeue", {
        SELECTED: None,
        f"{PREFIX}/claims/{GROUP}/{ONE}": "released for requeue",
        f"{PREFIX}/quarantine/{GROUP}/batch-00250-s00/hash/completion.json": "complete",
    })
    git(root, "checkout", "--detach", base)
    path = f"{PREFIX}/results/{GROUP}/{ONE}"
    remote = commit(root, "result changed before invalid requeue", {path: "corrected"})
    assert publication_blockers(root, base, candidate, remote) == [
        "selected aggregate task evidence changed: " + path,
    ]


def test_candidate_must_be_one_child_of_exact_base(graph):
    root, base, candidate = graph
    git(root, "checkout", "--detach", candidate)
    second = commit(root, "unvalidated extra", {"README.md": "extra"})
    assert "one ordinary child" in publication_blockers(root, base, second, base)[0]


def test_non_descendant_remote_fails_closed(graph):
    root, base, candidate = graph
    git(root, "checkout", "--orphan", "unrelated")
    remote = commit(root, "new unrelated root", {"README.md": "other history"})
    assert "not a verified descendant" in publication_blockers(root, base, candidate, remote)[0]


def test_serial_preflight_only_defers_live_finalization_or_pending_gate(tmp_path):
    now = datetime(2026, 12, 27, 10, 0, tzinfo=timezone.utc)
    claim = "work/orchestration/maintenance_claim.json"
    active = "work/translation_review/active_plan.json"
    def record(status, stage, expires):
        write(tmp_path, claim, json.dumps({"status": status, "stage": stage,
                                           "lease_expires_at": expires}))
    assert integration_deferral(tmp_path, now) is None
    record("active", "researching", "2026-12-27T10:06:00Z")
    assert integration_deferral(tmp_path, now) is None
    record("active", "finalizing", "2026-12-27T10:06:00Z")
    assert integration_deferral(tmp_path, now) == "active serial integration lease"
    record("active", "ready_for_finalize", "2026-12-27T10:06:00Z")
    assert integration_deferral(tmp_path, now) == "active serial integration lease"
    record("active", "finalizing", "2026-12-27T09:59:59Z")
    assert integration_deferral(tmp_path, now) is None
    record("released", "ready_for_finalize", "2026-12-27T10:06:00Z")
    assert integration_deferral(tmp_path, now) is None
    write(tmp_path, active, json.dumps({"status": "refresh_pending"}))
    assert integration_deferral(tmp_path, now) == "guarded policy refresh is pending"
    write(tmp_path, active, json.dumps({"status": "active"}))
    assert integration_deferral(tmp_path, now) is None


def test_unrecognized_candidate_task_group_fails_closed(graph):
    root, base, _ = graph
    path = f"{PREFIX}/aggregated/unexpected/{ONE}"
    candidate = commit(root, "unknown aggregate identity", {path: "unknown"})
    assert publication_blockers(root, base, candidate, base) == [
        "validated aggregate contains malformed task evidence path: " + path,
    ]
