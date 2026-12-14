"""Parse paper entries from README.md / ARCHIVE.md.

An entry is a line like:
    - [Anal. Chem. 2020] [Retip] Bonini, Paolo, et al. [Title](url) [\\[code\\]](...)
"""

import re

ENTRY_RE = re.compile(
    r"^- \[(?P<venue>[^\]]*?)\s*(?P<year>(?:19|20)\d{2})[^\]]*\]\s*"
    r"(?:\[(?P<model>[^\]]+)\]\s*)?"
    r"(?P<authors>[^\[]*?)\s*"
    r"\[(?P<title>[^\]]+)\]\((?P<url>[^)\s]+)\)"
)
ANCHOR_RE = re.compile(r"\s*<a id=.*?</a>\s*$")

# Top-level (##) headings whose entries are papers. Everything else is skipped.
PAPER_H2 = {"Papers", "Machine learning in small molecules chromatography"}


def clean_heading(text):
    return ANCHOR_RE.sub("", text).strip()


def parse_entries(lines):
    """Yield dicts for every paper entry, with the section it sits in.

    section    = the ### heading (or the ## heading when there is no ###)
    subsection = the last **bold** heading inside that section, if any
    """
    h2 = section = subsection = None
    for i, raw in enumerate(lines):
        line = raw.rstrip("\n")
        if line.startswith("## "):
            h2 = clean_heading(line[3:])
            section, subsection = (h2 if h2 != "Papers" else None), None
            continue
        if line.startswith("### "):
            section, subsection = clean_heading(line[4:]), None
            continue
        if line.startswith("**") and "**" in line[2:]:
            subsection = clean_heading(line.split("**")[1])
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
            "venue": m["venue"].strip(),
            "year": int(m["year"]),
            "model": (m["model"] or "").strip(),
            "first_author": m["authors"].split(",")[0].strip(),
            "title": m["title"].strip(),
            "url": m["url"].strip(),
        }
