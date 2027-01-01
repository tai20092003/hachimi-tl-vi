#!/usr/bin/env python3
"""Open the next translation wave from the deferred part of the pinned source.

Phase 4 of AUTOPILOT.md. Two steps, both deterministic:

  queue   write the extended queue (old batches byte for byte, new batches after
          them, upstream files of the new wave) into a checkout of the pinned
          queue commit. Commit and push that checkout, then run
  epoch   write the new epoch and progress metadata on main for that commit.

Entries are taken in the queue's own order (home before story), whole files at a
time, until the next file would pass --max-entries.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any

try:
    from scripts.sync_hachimi_source import SOURCE_LANGUAGE, SOURCE_REPO, collect
except ModuleNotFoundError:
    from sync_hachimi_source import SOURCE_LANGUAGE, SOURCE_REPO, collect

BATCHES = Path("work/source_batches")
TEMPLATES = Path("work/source_templates")


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def select_wave(records: list[dict[str, Any]], queued: dict[str, str], max_entries: int) -> list[dict[str, Any]]:
    """Next deferred records; the pinned source must still hold every queued one."""
    current = {record["uid"]: record["source_fingerprint"] for record in records}
    moved = [uid for uid, fingerprint in queued.items() if current.get(uid) != fingerprint]
    if moved:
        raise SystemExit(f"upstream checkout is not the pinned source: {len(moved)} queued entries differ")
    files: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        if record["uid"] not in queued:
            files.setdefault(record["source_path"], []).append(record)
    wave: list[dict[str, Any]] = []
    for rows in files.values():
        if wave and len(wave) + len(rows) > max_entries:
            break
        wave.extend(rows)
    return wave


def write_queue(queue_root: Path, upstream_root: Path, epoch: dict[str, Any], max_entries: int) -> dict[str, Any]:
    paths = sorted((queue_root / BATCHES).glob("batch-*.json"))
    batches = [load(path) for path in paths]
    if len(batches) != int(epoch["queue_total_batches"]):
        raise SystemExit("queue checkout does not match the current epoch")
    size = int(epoch["source_batch_size"])
    queued = {e["uid"]: e["source_fingerprint"] for batch in batches for e in batch["entries"]}
    records, _ = collect(upstream_root, epoch["source_commit"])
    wave = select_wave(records, queued, max_entries)
    if not wave:
        raise SystemExit("no deferred entries left")
    first = len(batches) + 1
    total = len(batches) + (len(wave) + size - 1) // size
    for number in range(first, total + 1):
        start = (number - first) * size
        dump(queue_root / BATCHES / f"batch-{number:05d}.json", {
            "schema_version": 1, "batch": number, "batch_count": total, "source_repo": SOURCE_REPO,
            "source_commit": epoch["source_commit"], "source_language": SOURCE_LANGUAGE,
            "entries": wave[start:start + size],
        })
    for source_path in dict.fromkeys(record["source_path"] for record in wave):
        target = queue_root / TEMPLATES / source_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((upstream_root / "localized_data" / source_path).read_bytes())
    short = {str(b["batch"]): len(b["entries"]) for b in batches if len(b["entries"]) < size}
    summary = {
        "schema_version": 1, "source_commit": epoch["source_commit"], "extends_epoch": epoch["epoch"],
        "extends_queue_git_commit": epoch["source_queue_git_commit"],
        "first_batch": first, "queue_total_batches": total, "wave_entries": len(wave),
        "wave_source_chars": sum(len(r["source_text"]) for r in wave),
        "wave_by_kind": dict(sorted(Counter(r["kind"] for r in wave).items())),
        "wave_files": len({r["source_path"] for r in wave}),
        "source_total_entries": len(records), "queued_entries": len(queued) + len(wave),
        "deferred_entries": len(records) - len(queued) - len(wave), "short_batches": short,
    }
    dump(queue_root / BATCHES / "wave.json", summary)
    return summary


def write_epoch(repo_root: Path, summary: dict[str, Any], queue_commit: str, name: str) -> dict[str, Any]:
    state_path, progress_path = repo_root / "work/parallel_state.json", repo_root / "work/translation_progress.json"
    state, progress = load(state_path), load(progress_path)
    old = load(repo_root / state["current_epoch_metadata"])
    if old["epoch"] != summary["extends_epoch"] or old["source_queue_git_commit"] != summary["extends_queue_git_commit"]:
        raise SystemExit("wave was built for another epoch")
    if progress["source_total_entries"] != summary["source_total_entries"]:
        raise SystemExit("source total differs from the progress record")
    chars = int(progress["queued_source_chars"]) + summary["wave_source_chars"]
    epoch = dict(old)
    epoch.pop("legacy_completed_entries", None)
    epoch.pop("legacy_reconciliation", None)
    epoch.update({
        "epoch": name, "extends_epoch": old["epoch"], "source_queue_git_commit": queue_commit,
        "first_parallel_batch": summary["first_batch"], "queue_total_batches": summary["queue_total_batches"],
        "queued_entries": summary["queued_entries"], "queued_source_chars": chars, "legacy_completed_batches": [],
        "wave": {key: summary[key] for key in ("first_batch", "wave_entries", "wave_source_chars", "wave_by_kind", "wave_files")},
        "roots": {kind: f"work/parallel/{name}/{kind}" for kind in old["roots"]},
        "notes": (
            f"Extends {old['epoch']} on the same pinned source. The queue commit keeps every earlier batch unchanged, "
            "adds this wave after them and carries the upstream files under work/source_templates. Dialogue files stay in "
            "work/asset_staging until every line is translated. Dialogue rules: PARALLEL_TRANSLATION.md, Home and story dialogue."
        ),
    })
    dump(repo_root / "work/parallel" / name / "epoch.json", epoch)
    state.update({"current_epoch": name, "current_epoch_metadata": f"work/parallel/{name}/epoch.json"})
    dump(state_path, state)
    progress.update({
        "source_batch_ref": queue_commit, "queued_entries": summary["queued_entries"], "queued_source_chars": chars,
        "deferred_entries": summary["deferred_entries"], "queue_total_batches": summary["queue_total_batches"],
        "short_batches": summary["short_batches"],
    })
    dump(progress_path, progress)
    return epoch


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = parser.add_subparsers(dest="step", required=True)
    queue = steps.add_parser("queue")
    queue.add_argument("--repo-root", type=Path, default=Path("."))
    queue.add_argument("--queue-root", type=Path, required=True, help="checkout of the current source_queue_git_commit")
    queue.add_argument("--upstream-root", type=Path, required=True, help="checkout of the pinned source_commit")
    queue.add_argument("--max-entries", type=int, default=20000)
    epoch = steps.add_parser("epoch")
    epoch.add_argument("--repo-root", type=Path, default=Path("."))
    epoch.add_argument("--wave", type=Path, required=True, help="wave.json written by the queue step")
    epoch.add_argument("--queue-commit", required=True)
    epoch.add_argument("--name", required=True)
    args = parser.parse_args()
    if args.step == "queue":
        state = load(args.repo_root / "work/parallel_state.json")
        result = write_queue(args.queue_root, args.upstream_root, load(args.repo_root / state["current_epoch_metadata"]), args.max_entries)
    else:
        result = write_epoch(args.repo_root, load(args.wave), args.queue_commit, args.name)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
