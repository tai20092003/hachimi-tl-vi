"""Regression tests for live worker-churn path filtering.

Matching uses the literal/single-star/double-star subset of Actions path globs
used in these workflows. The input is the actual push filter list from YAML,
not a duplicate hard-coded list. Negative patterns are applied in order.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(".github/workflows")
EPOCH = "work/parallel/zhcn-67f8551f7780/"
BATCH = "b0002/batch-00233-s01.json"


def push_patterns(filename):
    text = (ROOT / filename).read_text(encoding="utf-8")
    block = re.search(r"^  push:\n(.*?)(?=^  \w|^permissions:)", text, re.M | re.S)
    assert block, filename
    body = block.group(1)
    match = re.search(r"^    (paths|paths-ignore):\n(.*)", body, re.M | re.S)
    assert match, filename
    return match[1], re.findall(r'^      - "([^"]+)"$', match[2], re.M)


def matches(pattern, path):
    # Actions single-star cannot cross slash; double-star can.
    regex = re.escape(pattern).replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
    return re.fullmatch(regex, path) is not None


def triggers(filename, changed):
    kind, patterns = push_patterns(filename)
    assert patterns
    if kind == "paths-ignore":
        return any(not any(matches(p, file) for p in patterns) for file in changed)
    included = lambda file: _included(patterns, file)
    return any(included(file) for file in changed)


def _included(patterns, file):
    included = False
    for pattern in patterns:
        if matches(pattern.removeprefix("!"), file):
            included = not pattern.startswith("!")
    return included


@pytest.mark.parametrize("filename", ["validate.yml", "update-progress-dashboard.yml", "sync-root-readme-progress.yml"])
@pytest.mark.parametrize("kind", ["claims", "results"])
def test_checkpoint_alone_does_not_launch_expensive_push_workflow(filename, kind):
    assert not triggers(filename, [EPOCH + kind + "/" + BATCH])
    assert not triggers(filename, [EPOCH + kind + "/batch-00233-s01.json"])


@pytest.mark.parametrize("filename", ["validate.yml", "sync-root-readme-progress.yml"])
@pytest.mark.parametrize("claim", ["work/orchestration/maintenance_claim.json", "work/orchestration/domain_claims/domain-a.json"])
def test_maintenance_lease_only_does_not_launch_expensive_push_workflow(filename, claim):
    assert not triggers(filename, [claim])


@pytest.mark.parametrize("filename", ["validate.yml", "update-progress-dashboard.yml", "sync-root-readme-progress.yml"])
@pytest.mark.parametrize("kind", ["completed", "aggregated"])
def test_completion_and_aggregation_still_trigger_even_with_checkpoint(filename, kind):
    assert triggers(filename, [EPOCH + "claims/" + BATCH, EPOCH + kind + "/" + BATCH])


@pytest.mark.parametrize("filename", ["validate.yml", "update-progress-dashboard.yml", "sync-root-readme-progress.yml"])
def test_epoch_and_workflow_edits_still_trigger(filename):
    assert triggers(filename, [EPOCH + "epoch.json"])
    assert triggers(filename, [".github/workflows/" + filename])


def test_real_validation_and_orchestration_state_changes_still_trigger():
    assert triggers("validate.yml", [EPOCH + "results/" + BATCH, "localized_data/text_data_dict.json"])
    assert triggers("validate.yml", ["src/hachimi_tl_vi/translation_guard.py"])
    assert triggers("sync-root-readme-progress.yml", ["work/orchestration/state.json"])
    assert triggers("sync-root-readme-progress.yml", ["work/orchestration/checkpoints/checkpoint.md"])


@pytest.mark.parametrize("filename", ["update-progress-dashboard.yml", "sync-root-readme-progress.yml"])
def test_review_completion_and_periodic_catch_up_still_trigger(filename):
    assert triggers(filename, ["work/translation_review/completions/plan/batch.json"])
    assert triggers(filename, ["work/translation_review/merged/plan/batch.json"])
    text = (ROOT / filename).read_text(encoding="utf-8")
    assert 'cron: "*/5 * * * *"' in text
    assert "workflow_run:" in text and "types: [completed]" in text
