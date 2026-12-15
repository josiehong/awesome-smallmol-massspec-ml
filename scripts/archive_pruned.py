#!/usr/bin/env python3
"""Move reviewed papers from README.md to the archive (archive/<year>.csv).

Usage:
    python scripts/archive_pruned.py [--dry-run]

Reads pruning/candidates.csv and moves every row whose `decision` column is
`remove`. Each paper is written to the CSV of its publication year with its
section, subsection, citations, the exit bar it fell below, the reason and its verbatim README
line, so it can be moved back unchanged. Rows marked `keep` or left blank are
not touched.
"""

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_entries import parse_entries, write_archive  # noqa: E402
from citation_report import exemption  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates", default=ROOT / "pruning" / "candidates.csv", type=Path)
    ap.add_argument("--readme", default=ROOT / "README.md", type=Path)
    ap.add_argument("--archive", default=ROOT / "archive", type=Path, help="archive directory")
    ap.add_argument("--dry-run", action="store_true", help="show what would move, change nothing")
    args = ap.parse_args()

    with open(args.candidates, newline="") as f:
        to_remove = {r["title"].strip(): r for r in csv.DictReader(f)
                     if r["decision"].strip().lower() == "remove"}
    if not to_remove:
        print("No rows marked `remove` in", args.candidates)
        return

    readme_lines = args.readme.read_text().splitlines()
    entries = [e for e in parse_entries(readme_lines) if e["title"] in to_remove]
    missing = set(to_remove) - {e["title"] for e in entries}
    for t in missing:
        print(f"WARNING: not found in README (already moved or title edited): {t}")

    # Safety net: never move a dataset/resource or otherwise exempt paper,
    # even if it was marked `remove` by hand.
    cfg = json.loads((ROOT / "pruning" / "config.json").read_text())
    kept = []
    for e in entries:
        reason = exemption(e, cfg)
        if reason:
            print(f"SKIPPED (exempt: {reason}): {e['title']}")
        else:
            kept.append(e)
    entries = kept
    if not entries:
        print("Nothing to move.")
        return

    today = dt.date.today().isoformat()
    rows = []
    for e in entries:
        c = to_remove[e["title"]]
        print(f"{'Would move' if args.dry_run else 'Moving'}: [{e['year']}] [{e['section']}] {e['title']}")
        rows.append({**e, "citations": c.get("citations", ""), "threshold": c.get("exit_bar", ""),
                     "reason": c.get("reason", ""), "archived": today})

    if args.dry_run:
        return
    drop = {e["line_no"] for e in entries}
    args.readme.write_text("\n".join(l for i, l in enumerate(readme_lines) if i not in drop) + "\n")
    write_archive(args.archive, rows)
    print(f"Moved {len(entries)} papers to {args.archive}/<year>.csv")


if __name__ == "__main__":
    main()
