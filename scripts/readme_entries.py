"""Paper entries: parse them from README.md, read and write the archive CSVs.

An entry is a line like:
    - [Anal. Chem. 2020] [Retip] Bonini, Paolo, et al. [Title](url) [\\[code\\]](...)

The archive keeps the same fields in archive/<year>.csv (one file per publication
year). A paper moved out of the README also keeps its verbatim line (`line`), so it can
be moved back unchanged; for other rows the line is rebuilt from the fields.
"""

import csv
import re
from pathlib import Path

ENTRY_RE = re.compile(
    r"^- \[(?P<venue>[^\]]*?)\s*(?P<year>(?:19|20)\d{2})[^\]]*\]\s*"
    r"(?:\[(?P<model>[^\]]+)\]\s*)?"
    r"(?P<authors>[^\[]*?)\s*"
    r"\[(?P<title>[^\]]+)\]\((?P<url>[^)\s]+)\)"
)
ANCHOR_RE = re.compile(r"\s*<a id=.*?</a>\s*$")
CODE_RE = re.compile(r"\[\\\[code\\\]\]\(([^)\s]+)\)")
GROUP_RE = re.compile(r"^\*([^*].*?):?\*\s*$")  # italic group heading, e.g. *Self-Supervised Learning:*

ARCHIVE_COLS = ["section", "subsection", "group", "venue", "year", "model", "authors", "title", "url", "code",
                "citations", "threshold", "reason", "archived", "line"]

# Top-level (##) headings whose entries are papers. Everything else is skipped.
PAPER_H2 = {"Papers", "Machine learning in small molecules chromatography"}


def clean_heading(text):
    return ANCHOR_RE.sub("", text).strip()


def parse_entries(lines):
    """Yield dicts for every paper entry, with the section it sits in.

    section    = the ### heading (or the ## heading when there is no ###)
    subsection = the last **bold** heading inside that section, if any
    group      = the last *italic* heading inside that subsection, if any
    """
    h2 = section = subsection = group = None
    for i, raw in enumerate(lines):
        line = raw.rstrip("\n")
        if line.startswith("## "):
            h2 = clean_heading(line[3:])
            section, subsection, group = (h2 if h2 != "Papers" else None), None, None
            continue
        if line.startswith("### "):
            section, subsection, group = clean_heading(line[4:]), None, None
            continue
        if line.startswith("**") and "**" in line[2:]:
            subsection, group = clean_heading(line.split("**")[1]), None
            continue
        g = GROUP_RE.match(line)
        if g:
            group = g[1].strip()
            continue
        if h2 not in PAPER_H2 or not section:
            continue
        m = ENTRY_RE.match(line)
        if not m:
            continue
        yield {
            "line_no": i,
            "line": line,
            "section": section,
            "subsection": subsection or "",
            "group": group or "",
            "venue": m["venue"].strip(),
            "year": int(m["year"]),
            "model": (m["model"] or "").strip(),
            "authors": m["authors"].strip(),
            "first_author": m["authors"].split(",")[0].strip(),
            "title": m["title"].strip(),
            "url": m["url"].strip(),
            "code": (CODE_RE.search(line) or [None, ""])[1],
        }


def entry_line(e):
    """The README line for an entry (inverse of parse_entries)."""
    model = f"[{e['model']}] " if e.get("model") else ""
    code = f" [\\[code\\]]({e['code']})" if e.get("code") else ""
    return f"- [{e['venue']} {e['year']}] {model}{e['authors']} [{e['title']}]({e['url']}){code}"


def load_archive(archive_dir):
    """Every archived paper, from archive/<year>.csv."""
    rows = []
    for path in sorted(Path(archive_dir).glob("*.csv")):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                r["year"] = int(r["year"])
                r["first_author"] = r["authors"].split(",")[0].strip()
                r["line"] = r.get("line") or entry_line(r)  # verbatim README line when it came from there
                rows.append(r)
    return rows


def write_archive(archive_dir, rows):
    """Write archive rows to archive/<year>.csv, merging with what is there (same title replaces)."""
    archive_dir = Path(archive_dir)
    archive_dir.mkdir(exist_ok=True)
    by_year = {}
    for r in rows:
        by_year.setdefault(int(r["year"]), []).append(r)
    for year, new in by_year.items():
        path = archive_dir / f"{year}.csv"
        old = []
        if path.exists():
            with open(path, newline="") as f:
                old = list(csv.DictReader(f))
        titles = {r["title"] for r in new}
        merged = [r for r in old if r["title"] not in titles] + new
        merged.sort(key=lambda r: (r["section"], r["subsection"], r["group"], r["title"].lower()))
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=ARCHIVE_COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows(merged)
