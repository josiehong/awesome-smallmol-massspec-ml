#!/usr/bin/env python3
"""Build the field-wide reference set used to set pruning thresholds.

For each README section, query OpenAlex for papers in the target venues
(pruning/config.json -> reference.venues) published from reference.start_year on,
matching that section's search terms (reference.queries): the core topic must be
in the title, the ML or MS context in the title or abstract. A venue matches on any
of a paper's locations, so a conference paper whose primary record is arXiv still
counts when OpenAlex links it to the proceedings.

Writes pruning/reference.csv: section, year, citations, venue, openalex_id, doi, title.
The reference set only sets medians; nothing in it is added to the README.

Usage:  OPENALEX_API_KEY=... python scripts/build_reference.py
"""
import argparse
import csv
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from citation_report import get_json, BudgetExhausted, LookupError_  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def search(term, source_ids, years, work_type=None, check_abstract=True):
    filters = [f"title.search:{term['title']}"]
    if check_abstract:
        filters.append(f"title_and_abstract.search:{term['abstract']}")
    filters += [
               "locations.source.id:" + "|".join(source_ids),
               f"publication_year:{years[0]}-{years[1]}",
               f"type:{work_type}" if work_type else "type:article|review|preprint|conference-paper"]
    cursor = "*"
    while cursor:
        url = ("https://api.openalex.org/works?per_page=200&select=id,doi,display_name,publication_year,"
               "cited_by_count,locations,type&filter=" + urllib.parse.quote(",".join(filters))
               + "&cursor=" + urllib.parse.quote(cursor))
        d = get_json(url)
        if d is None:
            return
        yield from d["results"]
        cursor = d["meta"].get("next_cursor")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int, default=__import__("datetime").date.today().year,
                    help="last publication year to include (default: this year)")
    ap.add_argument("--out", type=Path, default=ROOT / "pruning" / "reference.csv")
    args = ap.parse_args()
    ref = json.load(open(ROOT / "pruning" / "config.json"))["reference"]
    names = {v: k for k, v in ref["venues"].items()}
    ml_ids = [ref["venues"][v] for v in ref["ml_venues"]]
    other_ids = [i for i in ref["venues"].values() if i not in ml_ids]
    years = (ref["start_year"], args.year)

    rows, seen = [], set()
    try:
        for section, q in ref["queries"].items():
            n0 = len(rows)
            for term, ids, check in ((t, ids, not (t.get("abstract_is_ml_context") and ids is ml_ids))
                                     for t in q["terms"] for ids in (other_ids, ml_ids)):
                for w in search(term, ids, years, q.get("type"), check):
                    title = (w["display_name"] or "").lower()
                    if any(x in title for x in ref.get("exclude_title_words", [])):
                        continue
                    key = (section, w["id"])
                    if key in seen:
                        continue
                    seen.add(key)
                    venue = next((names[s] for l in w["locations"]
                                  if (s := ((l.get("source") or {}).get("id") or "").split("/")[-1]) in names), "")
                    rows.append({"section": section, "year": w["publication_year"],
                                 "citations": w["cited_by_count"], "venue": venue,
                                 "openalex_id": w["id"].split("/")[-1], "doi": w.get("doi") or "",
                                 "title": w["display_name"] or ""})
            print(f"{len(rows) - n0:6d}  {section}")
    except (BudgetExhausted, LookupError_) as e:
        sys.exit(f"OpenAlex request failed ({type(e).__name__}: {e}); reference.csv not written.")

    rows.sort(key=lambda r: (r["section"], r["year"], -r["citations"]))
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} reference papers written to {args.out}")


if __name__ == "__main__":
    main()
