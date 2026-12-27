import json
from datetime import datetime, timedelta, timezone

from scripts.aggregate_parallel_results import quarantine_invalid_completion
from scripts.source_queue_recovery import accepted_recovered_queue_refs, resolve_restored_queue_ref


def test_source_queue_recovery_is_exactly_scoped(tmp_path):
    old = "a" * 40
    new = "b" * 40
    upstream = "c" * 40
    path = tmp_path / "work/source_queue_recovery.json"
    path.parent.mkdir()
    path.write_text(json.dumps({
        "schema_version": 1,
        "lost_source_queue_commit": old,
        "restored_source_queue_commit": new,
        "source_commit": upstream,
    }))
    assert resolve_restored_queue_ref(tmp_path, old, upstream) == new
    assert resolve_restored_queue_ref(tmp_path, old, "wrong-upstream") == old
    assert resolve_restored_queue_ref(tmp_path, "unknown-ref", upstream) == "unknown-ref"
    assert accepted_recovered_queue_refs(tmp_path, new, upstream) == (old,)
    assert accepted_recovered_queue_refs(tmp_path, "unknown-ref", upstream) == ()


def test_quarantine_preserves_evidence_releases_stale_claim_and_never_active(tmp_path):
    epoch = tmp_path / "work/parallel/epoch"
    marker = epoch / "completed/b0001/batch-00100-s00.json"
    result = epoch / "results/b0001/batch-00100-s00.json"
    claim = epoch / "claims/b0001/batch-00100-s00.json"
    for p in (marker, result, claim):
        p.parent.mkdir(parents=True, exist_ok=True)
    marker.write_bytes(b'{"marker":"original"}')
    result.write_bytes(b'{"result":"original"}')
    current = {
        "status": "active",
        "worker_id": "not-us",
        "lease_expires_at": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
    }
    claim.write_text(json.dumps(current))
    assert not quarantine_invalid_completion(epoch, marker, result, ["index mismatch"])
    assert marker.exists() and result.exists() and not (epoch / "quarantine").exists()
    assert json.loads(claim.read_text()) == current
    current["lease_expires_at"] = "2000-01-01T00:00:00+00:00"
    claim.write_text(json.dumps(current))
    assert quarantine_invalid_completion(epoch, marker, result, ["index mismatch"])
    assert not marker.exists() and result.exists()
    saved = list((epoch / "quarantine").rglob("completion.json"))
    assert len(saved) == 1 and saved[0].read_bytes() == b'{"marker":"original"}'
    assert (saved[0].parent / "result.json").read_bytes() == result.read_bytes()
    assert json.loads((saved[0].parent / "claim.json").read_text()) == current
    released = json.loads(claim.read_text())
    assert released["status"] == "released"
    assert released["partial_result_path"] == result.relative_to(tmp_path).as_posix()
