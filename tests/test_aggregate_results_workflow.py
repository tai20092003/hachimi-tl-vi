from pathlib import Path


def _workflow_text() -> str:
    return Path(".github/workflows/aggregate-results.yml").read_text(encoding="utf-8")


def test_aggregate_workflow_discards_ephemeral_report_before_clean_tree_guard() -> None:
    text = _workflow_text()
    cleanup = "rm -f work/aggregation_report.json"
    stage = "git add localized_data index.json work/parallel"
    clean_guard = 'git status --porcelain'

    assert cleanup in text
    assert text.index(cleanup) < text.index(stage) < text.index(clean_guard)


def test_aggregate_publish_tolerates_sustained_safe_main_churn() -> None:
    text = _workflow_text()

    assert "for attempt in $(seq 1 60); do" in text
    assert 'git rebase "$remote_main"' in text
    assert "git push origin HEAD:main" in text
    guard = "--validated-base"
    assert text.index(guard) < text.index('git rebase "$remote_main"') < text.index("git push origin HEAD:main")
    assert "git merge-base --is-ancestor" in text
    assert "for validation_attempt in 1 2 3 4 5; do" in text
    assert text.index('git fetch origin "$source_ref"') < text.index("python scripts/aggregate_parallel_results.py")
    assert "git push --force origin HEAD:main" not in text
    assert "sleep 0.2" in text
