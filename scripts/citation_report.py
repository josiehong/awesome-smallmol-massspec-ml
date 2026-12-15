#!/usr/bin/env python3
"""Look up citation counts for every paper in README.md and the archive, and plot them.

Each paper is compared with on-topic papers from the same section and publication
year in the target venues: the list's own papers plus the reference papers marked
on-topic in pruning/screening.csv (pruning/reference.csv is built by
scripts/build_reference.py). Papers before 2020 are kept, and papers younger than
3 years are not judged. Older papers enter (or return) at 80% of that median, and
leave when they are below 50% of it in two yearly reviews in a row; pruning/strikes.csv
records the reviews in which each README paper was below. See PRUNING.md.

Usage:
    python scripts/citation_report.py [--year 2026] [--out pruning] [--offline | --fill-missing] [--snapshot]

Writes to the output directory:
    citations.csv    every paper (README and archive) with its citations, citations/year,
                     same-year median, entry and exit bars and status
    strikes.csv      README papers below the exit bar, with the review years they were below in
    candidates.csv   papers in README.md to discard under the rule (see PRUNING.md), with
                     `decision` set to `remove`; change it to `keep` to overrule, then run
                     scripts/archive_pruned.py
    growth.csv       total citations received per year by the papers in the list
    figures/         overview.png: citations/year by section
                     growth.png: total citations received per year
    history/<date>/  with --snapshot, a dated copy of the CSVs, config.json and
                     overview_<date>.png

Citation counts come from OpenAlex (https://openalex.org). Without an API key,
requests share a small free daily budget per IP address; a full run uses about
two requests per paper. For your own budget, get a free key
(https://help.openalex.org/api/authentication/) and set OPENALEX_API_KEY.
"""

import argparse
import csv
import datetime as dt
import difflib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_entries import parse_entries, load_archive  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.openalex.org/works"
HEADERS = {"User-Agent": "awesome-list-citation-report/1.0"}
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s?#]+", re.I)
ARXIV_RE = re.compile(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", re.I)


# ---------------------------------------------------------------- OpenAlex lookup

class LookupError_(Exception):
    """OpenAlex could not be reached (rate limit, network); not the same as 'not found'."""


class BudgetExhausted(Exception):
    """The daily OpenAlex budget is used up; retrying today is pointless."""


def get_json(url, retries=4):
    key = os.environ.get("OPENALEX_API_KEY")
    headers = {**HEADERS, **({"Authorization": f"Bearer {key}"} if key else {})}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 429 and int(e.headers.get("Retry-After") or 0) > 60:
                raise BudgetExhausted(e.headers.get("Retry-After"))
            if e.code != 429 and e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(min(2 ** attempt, 30))
    raise LookupError_(url)


def doi_from_url(url):
    m = ARXIV_RE.search(url)
    if m:
        return f"10.48550/arxiv.{m[1]}"
    m = re.search(r"nature\.com/articles/(s\d{5}-\d{3}-\d{5}-\w)", url)
    if m:
        return f"10.1038/{m[1]}"
    m = DOI_RE.search(url)
    if not m:
        return None
    doi = m[0].rstrip("/.")
    while True:  # strip suffixes such as "v2.abstract" one at a time
        trimmed = re.sub(r"(\.abstract|\.full|\.pdf|/full|/abstract|v\d+)$", "", doi, flags=re.I)
        if trimmed == doi:
            break
        doi = trimmed
    return doi.lower()


def norm(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def lookup(entry):
    """Return (citations, openalex_id, matched_title, method).

    Looks up by DOI and by title, and keeps the best-cited match, because a
    preprint and its published version are sometimes separate OpenAlex records.
    """
    matches = []
    doi = doi_from_url(entry["url"])
    if doi:
        w = get_json(f"{API}/doi:{urllib.parse.quote(doi, safe='/')}")
        if w:
            matches.append((w, "doi"))
    q = urllib.parse.quote(re.sub(r"[,:|]", " ", entry["title"]))
    res = get_json(f"{API}?filter=title.search:{q}&per-page=10")
    for w in (res or {}).get("results", []):
        ratio = difflib.SequenceMatcher(None, norm(w.get("title") or ""), norm(entry["title"])).ratio()
        if ratio >= 0.9:
            matches.append((w, "title"))
    if not matches:
        return None, "", "", "not found"
    w, method = max(matches, key=lambda m: m[0].get("cited_by_count", 0))
    return w.get("cited_by_count", 0), w.get("id", ""), w.get("title", ""), method


def fetch_counts_by_year(rows):
    """Fill row["citations_by_year"] ({year: citations received that year}) in batches of 50."""
    need = [r for r in rows if r["openalex_id"] and r.get("citations_by_year") is None]
    by_id = {}
    for r in need:  # several README entries can map to one work (preprint + published version)
        by_id.setdefault(r["openalex_id"].rsplit("/", 1)[-1], []).append(r)
    ids = list(by_id)
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        res = get_json(f"{API}?filter=openalex_id:{'|'.join(chunk)}"
                       "&select=id,counts_by_year&per-page=50")
        for w in (res or {}).get("results", []):
            for r in by_id.get(w["id"].rsplit("/", 1)[-1], []):
                r["citations_by_year"] = {c["year"]: c["cited_by_count"] for c in w["counts_by_year"]}


# ---------------------------------------------------------------- pruning rule

def exemption(row, cfg):
    """Return the reason a paper is exempt from pruning, or "" if it is not."""
    if row["section"] in cfg.get("exempt_sections", []):
        return "exempt section"
    title = row["title"].lower()
    overridden = any(o["match"].lower() in title for o in cfg.get("not_exempt", []))
    for kw in [] if overridden else cfg.get("exempt_title_keywords", []):
        if re.search(rf"\b{re.escape(kw.lower())}\b", title):
            return f"dataset/resource ('{kw}' in title)"
    for ex in cfg.get("exempt", []):
        if ex["match"].lower() in (row["title"] + " " + row["model"]).lower():
            return ex["reason"]
    return ""


def field_medians(rows, ref_path, screening_path, cfg, year):
    """{(section, year): (median citations, number of papers)} over on-topic papers in the target venues.

    The pool is the list's own papers (README and archive) whose venue is a target venue,
    plus the reference papers marked on-topic in screening.csv, each under the section the
    screening assigned. Also returns the reference papers that have not been screened yet.
    """
    import statistics
    with open(ref_path, newline="") as f:
        ref = list(csv.DictReader(f))
    with open(screening_path, newline="") as f:
        screened = {r["openalex_id"]: r for r in csv.DictReader(f)}
    cites = {r["openalex_id"]: int(r["citations"]) for r in ref}
    listed = {r["openalex_id"].split("/")[-1] for r in rows if r["openalex_id"]}
    start, prefixes = cfg["reference"]["start_year"], tuple(cfg["reference"]["venue_abbreviations"])
    groups, seen = {}, set()
    for r in rows:
        oid = r["openalex_id"].split("/")[-1]
        if r["citations"] is None or r["year"] < start or not r["venue"].startswith(prefixes) or oid in seen:
            continue
        seen.add(oid)
        groups.setdefault((r["section"], r["year"]), []).append(r["citations"])
    for oid, s in screened.items():
        if s["on_topic"] == "yes" and oid not in listed and oid in cites and oid not in seen:
            seen.add(oid)
            groups.setdefault((s["section"], int(s["year"])), []).append(cites[oid])
    unscreened = {r["openalex_id"]: r for r in ref
                  if r["openalex_id"] not in screened and r["openalex_id"] not in listed and int(r["year"]) < year}
    return {k: (statistics.median(v), len(v)) for k, v in groups.items()}, list(unscreened.values())


def classify(row, cfg, year):
    """Status of a paper under the rule (see PRUNING.md).

    Archived papers stay `discard` (or `no code`) here; the report notes the ones that
    now clear the entry bar. A README paper below the exit bar gets a `strike`, and is
    discarded when it was also below in the previous yearly review.
    """
    archived = row["source"] == "ARCHIVE"
    if archived and row.get("reason", "").lower().startswith("no public code"):
        return "no code"
    if row["citations"] is None:
        return "discard" if archived else ("lookup error" if row["match"] == "error" else "not found")
    if row["year"] < cfg["reference"]["start_year"]:
        return "before"
    if year - row["year"] < cfg["grace_years"]:
        return "too new"
    if exemption(row, cfg):
        return "exempt"
    if archived:
        return "discard"
    if row["exit_bar"] is not None and row["citations"] < row["exit_bar"]:
        earlier = range(year - cfg["exit_reviews"] + 1, year)
        return "discard" if all(y in row["strike_years"] for y in earlier) else "strike"
    return "keep"


def read_strikes(path):
    """{title: set of review years in which the paper was below the exit bar}."""
    if not path.exists():
        return {}
    with open(path, newline="") as f:
        return {r["title"]: {int(y) for y in r["below_exit_bar_in"].split(";") if y}
                for r in csv.DictReader(f)}


def write_strikes(path, rows, year):
    """Record this review: add the year for README papers below the exit bar, remove it otherwise."""
    out = []
    for r in rows:
        if r["source"] != "README":
            continue
        years = set(r["strike_years"])
        (years.add if r["status"] in ("strike", "discard") else years.discard)(year)
        if years:
            out.append({"title": r["title"], "year": r["year"], "section": r["section"],
                        "below_exit_bar_in": ";".join(str(y) for y in sorted(years))})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["title", "year", "section", "below_exit_bar_in"])
        w.writeheader()
        w.writerows(out)


# ---------------------------------------------------------------- plots

# Colors from the dataviz reference palette (light mode).
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
COLORS = {
    "discard": "#f2a600",    # yellow: reviewed, archived (or to be archived) on citations
    "strike": "#e5484d",     # red: in the README, below the exit bar in this review only
    "keep": "#257de0",       # blue: reviewed, kept
    "no code": "#6a4ce2",    # violet: passes on citations, archived because no public code was found
    "before": "#0f4a96",     # dark blue: published before the reference period, always kept
    "exempt": "#00b894",     # aqua: dataset, always kept
    "too new": "#b8b8b8",    # gray: not reviewed yet
}
LABELS = {
    "discard": "Discarded",
    "strike": "Warned once",
    "keep": "Kept",
    "no code": "No public code",
    "before": "Before 2020 (always kept)",
    "exempt": "Dataset (always kept)",
    "too new": "Under 3 years",
}


def style_axes(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, length=0, labelsize=16)
    ax.set_xscale("log")
    from matplotlib.ticker import FuncFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def legend(ax, statuses):
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="o", linestyle="", markersize=8,
                      markerfacecolor=COLORS[s], markeredgecolor="white", label=LABELS[s])
               for s in COLORS if s in statuses]
    ax.figure.legend(handles=handles, loc="outside lower center", ncol=3, frameon=False,
                     fontsize=16, labelcolor=INK, columnspacing=1.2, handletextpad=0.3)


def plot(rows, cfg, year, fig_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    rows = [r for r in rows if r["citations"] is not None]
    sections = list(dict.fromkeys(r["section"] for r in rows))
    floor = 0.1  # log axis cannot show 0 citations/year

    # Overview: one row per section, one dot per paper.
    fig, ax = plt.subplots(figsize=(10.5, 0.7 * len(sections) + 2.2), layout="constrained")
    for i, sec in enumerate(sections):
        y = len(sections) - 1 - i
        sec_rows = [r for r in rows if r["section"] == sec]
        for j, r in enumerate(sec_rows):
            jitter = ((j * 37) % 11 - 5) / 22  # deterministic spread so dots don't stack
            ax.scatter(max(r["cites_per_year"], floor), y + jitter, s=48,
                       color=COLORS[r["status"]], edgecolor="white", linewidth=1.5, zorder=3)
    import textwrap
    ax.set_yticks(range(len(sections)),
                  [textwrap.fill(f"{s} (n={sum(r['section'] == s for r in rows)})", 32)
                   for s in reversed(sections)], color=INK)
    ax.set_ylim(-0.5, len(sections) - 0.5)
    style_axes(ax)
    ax.set_xlabel(f"Citations per year (OpenAlex, {year})", color=INK2, fontsize=16)
    ax.set_title("Papers by section", loc="left", color=INK, fontsize=19)
    legend(ax, {r["status"] for r in rows})
    fig.savefig(fig_dir / "overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def growth_table(rows):
    """Total citations received in each calendar year by the papers in the list."""
    cites, seen = {}, set()
    for r in rows:
        if r["openalex_id"] in seen:  # same work listed twice: count its citations once
            continue
        seen.add(r["openalex_id"])
        for y, n in (r.get("citations_by_year") or {}).items():
            cites[y] = cites.get(y, 0) + n
    return [{"year": y, "citations_received": cites[y]} for y in sorted(cites)]


def plot_growth(growth, year, fig_dir):
    """Line chart of citations received per year by all papers in the list."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    fig_dir.mkdir(parents=True, exist_ok=True)
    xs = [g["year"] for g in growth]
    ys = [g["citations_received"] for g in growth]
    fig, ax = plt.subplots(figsize=(9, 4.2), layout="constrained")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
    ax.tick_params(colors=INK2, length=0, labelsize=16)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)

    ax.plot(xs, ys, color=COLORS["keep"], linewidth=2, marker="o", markersize=8,
            markeredgecolor="white", markeredgewidth=2, zorder=3)
    if xs and xs[-1] == year:
        ax.annotate(f"{ys[-1]:,} (to date)", (xs[-1], ys[-1]), xytext=(-14, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=14, color=INK2)
    ax.set_title("Citations per year", loc="left", color=INK, fontsize=19)
    ax.set_ylabel("Citations (OpenAlex)", color=INK2, fontsize=16)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ticks = [y for y in xs if (xs[-1] - y) % 2 == 0]  # every other year, ending at the latest
    ax.set_xticks(ticks, [str(y) for y in ticks])

    fig.savefig(fig_dir / "growth.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--readme", default=ROOT / "README.md", type=Path)
    ap.add_argument("--archive", default=ROOT / "archive", type=Path, help="archive directory")
    ap.add_argument("--out", default=ROOT / "pruning", type=Path)
    ap.add_argument("--year", default=dt.date.today().year, type=int, help="review year")
    ap.add_argument("--offline", action="store_true",
                    help="reuse citation counts in citations.csv; only re-apply config.json and replot")
    ap.add_argument("--fill-missing", action="store_true",
                    help="reuse counts in citations.csv and query OpenAlex only for papers without one")
    ap.add_argument("--snapshot", action="store_true",
                    help="also copy the CSVs, config and overview plot to <out>/history/<today>/ as a record")
    args = ap.parse_args()

    cfg = json.loads((args.out / "config.json").read_text())
    entries = [{**e, "source": "README"} for e in parse_entries(args.readme.read_text().splitlines())]
    n_readme = len(entries)
    entries += [{**e, "source": "ARCHIVE"} for e in load_archive(args.archive)]
    print(f"Found {n_readme} papers in {args.readme.name} and {len(entries) - n_readme} in "
          f"{args.archive.name}/" + ("" if args.offline else "; querying OpenAlex..."))

    cached = {}
    if args.offline or args.fill_missing:
        with open(args.out / "citations.csv", newline="") as f:
            cached = {r["title"]: r for r in csv.DictReader(f)}

    rows = []
    for n, e in enumerate(entries, 1):
        if args.offline:
            c = cached.get(e["title"])
            if c is None:
                print(f"  not in citations.csv (run without --offline): {e['title'][:70]}")
            cites = int(c["citations"]) if c and c["citations"] else None
            oa_id, oa_title, method = (c["openalex_id"], c["openalex_title"], c["match"]) if c else ("", "", "not found")
        else:
            c = cached.get(e["title"])
            if args.fill_missing and c and c["citations"]:
                cites, oa_id, oa_title, method = int(c["citations"]), c["openalex_id"], c["openalex_title"], c["match"]
            else:
                try:
                    cites, oa_id, oa_title, method = lookup(e)
                except LookupError_:
                    cites, oa_id, oa_title, method = None, "", "", "error"
                except BudgetExhausted as ex:
                    mins = int(ex.args[0] or 0) // 60
                    sys.exit("\nOpenAlex daily budget is used up (resets in about "
                             f"{mins} min, at midnight UTC). Nothing was written.\n"
                             "Get a free key at https://help.openalex.org/api/authentication/ "
                             "and set OPENALEX_API_KEY, or try again after the reset.")
                time.sleep(0.3)
        age = max(args.year - e["year"], 1)
        row = {**e, "citations": cites, "age_years": age,
               "cites_per_year": round(cites / age, 2) if cites is not None else None,
               "openalex_id": oa_id, "openalex_title": oa_title, "match": method,
               "citations_by_year": None}
        c = cached.get(e["title"])
        if c and c.get("citations_by_year") and (args.offline or row["openalex_id"] == c["openalex_id"]):
            row["citations_by_year"] = {int(k): v for k, v in json.loads(c["citations_by_year"]).items()}
        rows.append(row)

    if not args.offline:
        try:
            fetch_counts_by_year(rows)
        except (LookupError_, BudgetExhausted):
            print("WARNING: could not fetch per-year citation counts; growth.png will be incomplete.")

    # Bars = fractions of the median citations of on-topic papers in the same section
    # published in the same year (list papers + screened reference papers).
    ref_path, scr_path = args.out / "reference.csv", args.out / "screening.csv"
    for p in (ref_path, scr_path):
        if not p.exists():
            sys.exit(f"{p} is missing; run scripts/build_reference.py and screen the new papers first.")
    medians, unscreened = field_medians(rows, ref_path, scr_path, cfg, args.year)
    min_n = cfg["reference"]["min_reference_papers"]
    strikes = read_strikes(args.out / "strikes.csv")
    for n, row in enumerate(rows, 1):
        med, n_ref = medians.get((row["section"], row["year"]), (None, 0))
        row["section_median"], row["reference_n"] = med, n_ref
        has_bar = med is not None and n_ref >= min_n
        row["entry_bar"] = round(cfg["entry_fraction"] * med, 2) if has_bar else None
        row["exit_bar"] = round(cfg["exit_fraction"] * med, 2) if has_bar else None
        row["strike_years"] = strikes.get(row["title"], set()) - {args.year}
        row["status"] = classify(row, cfg, args.year)
        row["exempt_reason"] = exemption(row, cfg) if row["status"] == "exempt" else ""
        print(f"  [{n:>3}/{len(rows)}] {row['status']:<10} {str(row['citations']):>6}  {row['title'][:70]}")
    years = range(cfg["reference"]["start_year"], args.year - cfg["grace_years"] + 1)
    print(f"\nEntry / exit bars in citations ({cfg['entry_fraction']:.0%} / {cfg['exit_fraction']:.0%} of the "
          f"median of on-topic, same-section, same-year papers; none when fewer than {min_n}) for the "
          "years under review:")
    for sec in dict.fromkeys(r["section"] for r in rows):
        cells = []
        for y in years:
            med, n_ref = medians.get((sec, y), (None, 0))
            cells.append(f"{y}: {cfg['entry_fraction'] * med:5.1f}/{cfg['exit_fraction'] * med:5.1f} "
                         f"(n={n_ref:>2})" if n_ref >= min_n else f"{y}:  none/ none  (n={n_ref:>2})")
        print("  " + "   ".join(cells) + f"   {sec}")

    args.out.mkdir(exist_ok=True)
    cols = ["source", "section", "subsection", "year", "venue", "model", "first_author", "title", "url",
            "citations", "age_years", "cites_per_year", "section_median", "reference_n", "entry_bar", "exit_bar", "status",
            "exempt_reason",
            "match", "openalex_id", "openalex_title", "citations_by_year"]
    with open(args.out / "citations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows({**r, "citations_by_year": json.dumps(r["citations_by_year"], sort_keys=True)
                     if r["citations_by_year"] else ""} for r in rows)

    growth = growth_table(rows)
    with open(args.out / "growth.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "citations_received"])
        w.writeheader()
        w.writerows(growth)

    write_strikes(args.out / "strikes.csv", rows, args.year)
    for r in rows:
        if r["status"] == "strike":
            print(f"WARNING: below the exit bar in this review ({r['citations']} < {r['exit_bar']}); it is "
                  f"archived if it is below again next year: {r['title']}")
    cand = [r for r in rows if r["status"] == "discard" and r["source"] == "README"]
    with open(args.out / "candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["decision", "reason"] + cols + ["line"], extrasaction="ignore")
        w.writeheader()
        w.writerows({**r, "decision": "remove",
                     "reason": f"below exit bar in {cfg['exit_reviews']} reviews in a row: {r['citations']} "
                               f"citations < {r['exit_bar']} ({cfg['exit_fraction']:.0%} of the median of "
                               f"{r['reference_n']} on-topic papers from {r['year']})"}
                    for r in cand)

    for r in rows:
        if r["source"] != "ARCHIVE" or r["citations"] is None or r["status"] == "no code":
            continue
        if r["year"] < cfg["reference"]["start_year"]:
            why = f"published before {cfg['reference']['start_year']}, so it is kept under the current rule"
        elif r["year"] > args.year - cfg["grace_years"]:
            continue
        elif r["entry_bar"] is not None and r["citations"] >= r["entry_bar"]:
            why = f"at or above its entry bar ({r['citations']} >= {r['entry_bar']}); check for public code"
        elif r["entry_bar"] is None:
            why = "its section and year have too few reference papers for a bar"
        else:
            continue
        print(f"NOTE: archived paper passes the current rule ({why}); consider restoring it: {r['title']}")

    plot(rows, cfg, args.year, args.out / "figures")
    plot_growth(growth, args.year, args.out / "figures")

    dups = {}
    for r in rows:
        if r["openalex_id"]:
            dups.setdefault(r["openalex_id"], []).append(r["title"])
    for titles in (t for t in dups.values() if len(t) > 1):
        print("\nNOTE: these README entries are the same OpenAlex work (e.g., preprint and published "
              "version); citations are counted once in growth.csv:\n  - " + "\n  - ".join(titles))

    if unscreened:
        print(f"\nNOTE: {len(unscreened)} reference papers are not in pruning/screening.csv yet. Screen them "
              "(on_topic yes/no, with section) so they count toward the medians and can be considered "
              "for the list; see PRUNING.md.")

    errors = [r for r in rows if r["match"] == "error"]
    if errors:
        print(f"\nWARNING: {len(errors)} lookups failed (OpenAlex rate limit or network). "
              "Run again with --fill-missing before using these results.")
    if args.snapshot and errors:
        print("Snapshot NOT saved because some lookups failed.")
    elif args.snapshot:
        import shutil
        snap = args.out / "history" / dt.date.today().isoformat()
        if snap.exists():
            shutil.rmtree(snap)
        snap.mkdir(parents=True)
        for name in ("citations.csv", "candidates.csv", "strikes.csv", "growth.csv", "reference.csv", "config.json"):
            shutil.copy2(args.out / name, snap / name)
        shutil.copy2(args.out / "figures" / "overview.png", snap / f"overview_{snap.name}.png")
        print(f"Snapshot saved to {snap}")

    missing = [r for r in rows if r["citations"] is None and r["match"] != "error"]
    print(f"\n{len(cand)} papers in README to discard, written to {args.out / 'candidates.csv'}")
    print(f"Figures written to {args.out / 'figures'}")
    if missing:
        print(f"{len(missing)} papers not found in OpenAlex (check them by hand):")
        for r in missing:
            print(f"  - {r['title']}")


if __name__ == "__main__":
    main()
