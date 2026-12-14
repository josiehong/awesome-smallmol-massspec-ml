#!/usr/bin/env python3
"""Move reviewed papers from README.md to ARCHIVE.md.

Usage:
    python scripts/archive_pruned.py [--dry-run]

Reads pruning/candidates.csv and moves every row whose `decision` column is
`remove`. Each entry keeps its exact text and lands under the same section
(and bold subsection) heading in ARCHIVE.md. Rows marked `keep` or left blank
are not touched.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_entries import parse_entries  # noqa: E402
from citation_report import exemption  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_HEADER = """# Archive

Papers moved out of the [main list](README.md) under the [pruning policy](PRUNING.md).
They are older papers with low citations per year for their section. If one of them
has become important again, move it back with a pull request that gives the reason.

## Papers
"""


def insert_into_archive(text, entry):
    """Insert entry['line'] under ### section / **subsection** in the archive text."""
    lines = text.rstrip("\n").split("\n")
    sec_head = f"### {entry['section']}"
    sub_head = f"**{entry['subsection']}**" if entry["subsection"] else None

    if sec_head not in lines:
        lines += ["", sec_head, ""]
    start = lines.index(sec_head) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith(("## ", "### "))), len(lines))

    if sub_head:
        block = lines[start:end]
        if sub_head not in block:
            new = ([] if end > 0 and lines[end - 1] == "" else [""]) + [sub_head, ""]
            lines[end:end] = new
            end += len(new)
        start = lines.index(sub_head, start) + 1
        end = next((i for i in range(start, end) if lines[i].startswith("**")), end)

    # Keep entries in reverse chronological order inside the block.
    pos = start
    while pos < end and lines[pos].strip() == "":
        pos += 1
    block_entries = [e for e in parse_entries_block(lines, pos, end)]
    insert_at = end
    for idx, year in block_entries:
        if year < entry["year"]:
            insert_at = idx
            break
    else:
        # After the last entry of the block (not after trailing blank lines).
        if block_entries:
            insert_at = block_entries[-1][0] + 1
        else:
            insert_at = pos
    lines.insert(insert_at, entry["line"])
    return "\n".join(lines) + "\n"


def parse_entries_block(lines, start, end):
    import re
    for i in range(start, end):
        m = re.match(r"^- \[[^\]]*?((?:19|20)\d{2})[^\]]*\]", lines[i])
        if m:
            yield i, int(m[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--candidates", default=ROOT / "pruning" / "candidates.csv", type=Path)
    ap.add_argument("--readme", default=ROOT / "README.md", type=Path)
    ap.add_argument("--archive", default=ROOT / "ARCHIVE.md", type=Path)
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

    archive = args.archive.read_text() if args.archive.exists() else ARCHIVE_HEADER
    for e in entries:
        print(f"{'Would move' if args.dry_run else 'Moving'}: [{e['section']}] {e['title']}")
        archive = insert_into_archive(archive, e)

    if args.dry_run:
        return
    drop = {e["line_no"] for e in entries}
    args.readme.write_text("\n".join(l for i, l in enumerate(readme_lines) if i not in drop) + "\n")
    args.archive.write_text(archive)
    print(f"Moved {len(entries)} papers to {args.archive.name}")


if __name__ == "__main__":
    main()
