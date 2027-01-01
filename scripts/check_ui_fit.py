"""Report interface and caption text that does not fit its control.

Without --entries it measures the checked-out localized_data. With --entries it
measures a worker's draft: a JSON list of {source_path, json_path, source_text,
translation}. Exit 1 when anything does not fit.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from hachimi_tl_vi.ui_fit import CAPTION_FILES, INTERFACE_FILES, UiFit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument("--entries", type=Path)
    args = parser.parse_args()

    fit = UiFit(args.repo_root / "glossary")
    problems: list[dict[str, object]] = []
    if args.entries:
        for entry in json.loads(args.entries.read_text(encoding="utf-8")):
            text = str(entry["translation"])
            reason = fit.check(entry["source_path"], entry["json_path"], text, source_text=entry.get("source_text"))
            if reason:
                problems.append({"file": entry["source_path"], "path": entry["json_path"], "text": text, "reason": reason})
    else:
        root = args.repo_root / "localized_data"
        for name in (*INTERFACE_FILES, *CAPTION_FILES, *fit.dialogue_files(root)):
            document = json.loads((root / name).read_text(encoding="utf-8"))
            problems += [{"file": name, "path": p, "text": t, "reason": r} for p, t, r in fit.check_document(name, document)]
    print(json.dumps({"too_wide": len(problems), "items": problems}, ensure_ascii=False, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
