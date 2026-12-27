"""Production gating must honor and recompute the Sync Context evidence guards."""
import copy
import json
from pathlib import Path

from scripts.canonical_findings import active_findings, refresh_canonical_resolutions
from scripts.merge_translation_review import _defer_for_open_findings
from scripts.review_finding_resolution import refresh_review_resolutions

ROOT = Path(__file__).resolve().parents[1]
FINDING = "cf-f6302c57277dc9bc"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def find(ledger):
    return next(item for item in ledger["findings"] if item["finding_id"] == FINDING)


def test_runtime_rechecks_negative_guard_instead_of_reopening_or_trusting_it():
    ledger_path = ROOT / "glossary/canonical_findings.json"
    original = ledger_path.read_bytes()
    raw = {"schema_version": 1, "findings": [find(json.loads(original))]}
    refreshed = refresh_review_resolutions(ROOT, raw)
    assert find(refreshed)["canonical_resolution"]["term_id"] == "common.world.umamusume"
    assert active_findings(refreshed) == []
    assert refresh_review_resolutions(ROOT, refreshed) == refreshed

    # A new, real occurrence of the generic term is evidence the original scope
    # may be wrong. Do not preserve yesterday's context_guard on trust.
    changed = copy.deepcopy(refreshed)
    row = find(changed)
    row["evidence"].append(dict(row["evidence"][0], source_text="赛马娘", current_text="Mã Nương", json_path=["6", "1"]))
    assert [item["finding_id"] for item in active_findings(refresh_review_resolutions(ROOT, changed))] == [FINDING]
    assert ledger_path.read_bytes() == original


def test_actual_priority_trainee_items_do_not_inherit_the_fuchu_proper_name_finding():
    base = ROOT / "work/translation_review"
    plan = "tr-p3-67f8551f7780-299f1ca1727f-b5c0bcb3bd-82467f619f"
    ledger = load(ROOT / "glossary/canonical_findings.json")
    broad = active_findings(refresh_canonical_resolutions(ROOT, ledger))
    corrected = active_findings(refresh_review_resolutions(ROOT, ledger))
    exercised = 0
    for number in (55, 56, 57, 58):
        batch = load(base / "batches" / plan / f"{plan}-b{number:04d}.json")
        records = [{"action": "revise", "item": item} for item in batch["items"] if "育成赛马娘" in item["source_text"]]
        naive, resolved = copy.deepcopy(records), copy.deepcopy(records)
        _defer_for_open_findings(naive, broad)
        _defer_for_open_findings(resolved, corrected)
        assert all(FINDING in decision.get("canonical_findings", []) for decision in naive)
        assert all(FINDING not in decision.get("canonical_findings", []) for decision in resolved)
        exercised += len(resolved)
    assert exercised >= 60
