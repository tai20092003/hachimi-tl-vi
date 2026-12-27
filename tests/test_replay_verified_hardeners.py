from pathlib import Path
import json
import pytest

from scripts import replay_verified_hardeners as r

ROOT = Path(__file__).resolve().parents[1]


def test_reviewed_hardener_coverage_and_precedence():
    order = r.checked_order(ROOT)
    assert order.index("harden_verified_title_metadata") < order.index("harden_verified_standalone_skill_collisions")
    assert order.index("harden_verified_standalone_skill_collisions") < order.index("harden_wonder_acute_yumori_wagokoro_finding")
    assert order.index("harden_verified_runner_horsepower") < order.index("harden_verified_lucky_seven_titles")
    assert "harden_verified_lucky_seven_titles" in r.COMPILE_AFTER


def test_unknown_verified_hardener_is_fail_closed(tmp_path, monkeypatch):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/harden_verified_unknown.py").touch()
    monkeypatch.setattr(r, "ORDER", ())
    monkeypatch.setattr(r, "COMPILE_AFTER", frozenset())
    with pytest.raises(ValueError, match="unregistered"):
        r.checked_order(tmp_path)


def test_missing_named_hardener_is_fail_closed(tmp_path, monkeypatch):
    (tmp_path / "scripts").mkdir()
    monkeypatch.setattr(r, "ORDER", ("harden_verified_known",))
    monkeypatch.setattr(r, "COMPILE_AFTER", frozenset())
    with pytest.raises(ValueError, match="missing_files"):
        r.checked_order(tmp_path)


@pytest.mark.parametrize("mutation, restored", [
    ("reorder", True), ("changed", False), ("added", False),
    ("removed", False), ("duplicate", False), ("metadata", False),
])
def test_order_normalization_never_erases_review_changes(tmp_path, monkeypatch, mutation, restored):
    original = {"schema_version": 1, "decisions": [{"decision_id": "a", "vi": "A"}, {"decision_id": "b", "vi": "B"}]}
    old = json.dumps(original).encode()
    value = json.loads(old)
    if mutation == "reorder":
        value["decisions"].reverse()
    elif mutation == "changed":
        value["decisions"][0]["vi"] = "C"
    elif mutation == "added":
        value["decisions"].append({"decision_id": "c", "vi": "C"})
    elif mutation == "removed":
        value["decisions"].pop()
    elif mutation == "duplicate":
        value["decisions"].append(value["decisions"][0])
    else:
        value["schema_version"] = 2
    path = tmp_path / r.REVIEW_PATH
    path.parent.mkdir(parents=True)
    new = json.dumps(value).encode()
    path.write_bytes(new)
    monkeypatch.setattr(r.subprocess, "check_output", lambda *a, **kw: old)
    assert r.preserve_exact_order(tmp_path) is restored
    assert path.read_bytes() == (old if restored else new)


def test_workflow_replay_always_runs_after_legacy_loop_before_generation():
    plan = (ROOT / ".github/workflows/sync-translation-review-plan.yml").read_text()
    context = (ROOT / ".github/workflows/sync-context.yml").read_text()
    for text in (plan, context):
        assert '"scripts/replay_verified_hardeners.py"' in text
        assert '"scripts/harden_verified_*.py"' in text
    assert plan.index('python "$script"') < plan.index("python scripts/replay_verified_hardeners.py") < plan.index("python scripts/build_source_bridge_risk_registry.py") < plan.index("python scripts/canonical_findings.py --repo-root")
    before_apply, after_apply = context.split("- name: Apply explicit reviewed terminology locks", 1)
    assert before_apply.index('python "$script"') < before_apply.index("python scripts/replay_verified_hardeners.py")
    assert after_apply.index('python "$script"') < after_apply.index("python scripts/replay_verified_hardeners.py") < after_apply.index("python scripts/build_source_bridge_risk_registry.py")
