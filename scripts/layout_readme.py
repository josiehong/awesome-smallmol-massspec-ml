#!/usr/bin/env python3
"""Show the best-known papers of long README sections first and collapse the rest.

Usage:
    python scripts/layout_readme.py [--dry-run]

For each section listed under `collapse.sections` in pruning/config.json, every group of
entries (under a **subsection** or *group* heading) is split in two:

    shown      papers before the reference period (2020), papers at most
               `always_show_max_age` years old (too new to rank by citations), papers
               with at least `show_at_median_multiple` x the median citations of
               same-topic papers from the same year, and papers matched by
               `always_show` (model name or part of the title)
    collapsed  everything else, inside a <details> block below the shown papers

Citations and medians come from pruning/citations.csv, so run scripts/citation_report.py
first. Entry lines are never changed, only moved, and each part keeps the original
(newest-first) order. Running the script again gives the same result. The layout does not
affect pruning: the report reads entries inside and outside <details> alike.
"""

import argparse
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_entries import ENTRY_RE, GROUP_RE, clean_heading  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DETAILS_RE = re.compile(r"^\s*</?(details|summary)\b.*$")


def is_heading(line):
    return line.startswith(("## ", "### ")) or (line.startswith("**") and "**" in line[2:]) \
        or bool(GROUP_RE.match(line))


def shown(title, model, year, cites, cfg, review_year):
    """True if the paper stays in view."""
    rule = cfg["collapse"]
    if any(p == model or p.lower() in title.lower() for p in rule.get("always_show", [])):
        return True
    if review_year - year <= rule.get("always_show_max_age", 0):
        return True
    c = cites.get(title)
    if c is None:  # not looked up yet: keep it visible until the next report
        return True
    if int(c["year"]) < cfg["reference"]["start_year"]:
        return True
    med, n = c["section_median"], int(c["reference_n"] or 0)
    if not med or n < cfg["reference"]["min_reference_papers"] or not c["citations"]:
        return False
    return int(c["citations"]) >= rule["show_at_median_multiple"] * float(med)


def rebuild(block, cites, cfg, review_year):
    """Lines of one heading-delimited block, with its entries split into shown and collapsed."""
    entries = [l for l in block if ENTRY_RE.match(l)]
    if not entries:
        return block
    text = [l for l in block if l.strip() and not ENTRY_RE.match(l) and not DETAILS_RE.match(l)]
    trailing = 0  # blank lines after the entries, kept as they are
    for l in reversed(block):
        if l.strip():
            break
        trailing += 1
    show, more = [], []
    for l in entries:
        m = ENTRY_RE.match(l)
        keep = shown(m["title"].strip(), (m["model"] or "").strip(), int(m["year"]), cites, cfg, review_year)
        (show if keep else more).append(l)
    out = [""]
    for t in text:
        out += [t, ""]
    out += show
    if more:
        out += ([""] if show else []) + ["<details>", f"<summary>More papers ({len(more)})</summary>", ""]
        out += more + ["", "</details>"]
    return out + [""] * max(trailing, 1)


def layout(lines, cites, cfg, review_year):
    sections = set(cfg["collapse"]["sections"])
    out, i, moved = [], 0, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("### ") and clean_heading(line[4:]) in sections:
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith(("## ", "### "))), len(lines))
            # split the section into heading-delimited blocks
            out.append(line)
            j = i + 1
            while j < end:
                k = next((x for x in range(j, end) if is_heading(lines[x])), end)
                if k == j:  # a heading line
                    out.append(lines[j])
                    j += 1
                    continue
                new = rebuild(lines[j:k], cites, cfg, review_year)
                moved += sum(1 for l in new if l.startswith("<summary>"))
                out += new
                j = k
            i = end
        else:
            out.append(line)
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--readme", default=ROOT / "README.md", type=Path)
    ap.add_argument("--citations", default=ROOT / "pruning" / "citations.csv", type=Path)
    ap.add_argument("--year", default=dt.date.today().year, type=int, help="review year")
    ap.add_argument("--dry-run", action="store_true", help="print what would be collapsed, change nothing")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "pruning" / "config.json").read_text())
    with open(args.citations, newline="") as f:
        cites = {r["title"]: r for r in csv.DictReader(f) if r["source"] == "README"}
    lines = args.readme.read_text().splitlines()
    new = layout(lines, cites, cfg, args.year)

    before = sorted(l for l in lines if ENTRY_RE.match(l))
    after = sorted(l for l in new if ENTRY_RE.match(l))
    assert before == after, "entry lines changed; nothing written"
    in_details, collapsed = False, 0
    for l in new:
        in_details = (in_details or l.startswith("<details>")) and not l.startswith("</details>")
        collapsed += in_details and bool(ENTRY_RE.match(l))
    print(f"{collapsed} papers collapsed, {len(after)} in total")
    if args.dry_run:
        return
    args.readme.write_text("\n".join(new) + "\n")
    print(f"Wrote {args.readme}")


if __name__ == "__main__":
    main()
