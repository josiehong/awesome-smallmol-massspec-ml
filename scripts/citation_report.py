#!/usr/bin/env python3
"""Look up citation counts for every paper in README.md and ARCHIVE.md and plot them.

Archived papers stay in the calculation: they count toward each section's median,
so pruning does not keep raising the bar.

Usage:
    python scripts/citation_report.py [--year 2026] [--out pruning] [--offline | --fill-missing] [--snapshot]

Writes to the output directory:
    citations.csv    every paper (README and ARCHIVE) with its citations, citations/year,
                     section median, threshold and status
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
from readme_entries import parse_entries  # noqa: E402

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


def section_medians(rows):
    """Median citations/year per section over every paper that has a count."""
    import statistics
    by_sec = {}
    for r in rows:
        if r["cites_per_year"] is not None:
            by_sec.setdefault(r["section"], []).append(r["cites_per_year"])
    return {sec: round(statistics.median(v), 2) for sec, v in by_sec.items()}


def classify(row, cfg, year):
    if row["source"] == "ARCHIVE":
        return "discard"
    if row["citations"] is None:
        return "lookup error" if row["match"] == "error" else "not found"
    if year - row["year"] < cfg["min_age_years"]:
        return "too new"
    if exemption(row, cfg):
        return "exempt"
    if row["cites_per_year"] < row["threshold"]:
        return "discard"
    return "keep"


# ---------------------------------------------------------------- plots

# Colors from the dataviz reference palette (light mode).
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"
COLORS = {
    "discard": "#f2a600",    # yellow: reviewed, below threshold (archived or to be archived)
    "keep": "#257de0",       # blue: reviewed, at or above threshold
    "exempt": "#00b894",     # aqua: dataset, never pruned
    "too new": "#b8b8b8",    # gray: not reviewed yet
}
LABELS = {
    "discard": "Reviewed and discarded",
    "keep": "Reviewed and kept",
    "exempt": "Dataset (never pruned)",
    "too new": "Too new to review",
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


def legend(ax, statuses, line_label="Threshold"):
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="o", linestyle="", markersize=8,
                      markerfacecolor=COLORS[s], markeredgecolor="white", label=LABELS[s])
               for s in COLORS if s in statuses]
    handles.append(Line2D([], [], color=INK, linewidth=1.5, linestyle="--", label=line_label))
    ax.figure.legend(handles=handles, loc="lower center", ncol=3,
                     frameon=False, fontsize=16, labelcolor=INK)


def plot(rows, cfg, year, fig_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    rows = [r for r in rows if r["citations"] is not None]
    sections = list(dict.fromkeys(r["section"] for r in rows))
    floor = 0.1  # log axis cannot show 0 citations/year

    # Overview: one row per section, one dot per paper.
    fig, ax = plt.subplots(figsize=(12, 0.95 * len(sections) + 2.5))
    for i, sec in enumerate(sections):
        y = len(sections) - 1 - i
        sec_rows = [r for r in rows if r["section"] == sec]
        for j, r in enumerate(sec_rows):
            jitter = ((j * 37) % 11 - 5) / 30  # deterministic spread so dots don't stack
            ax.scatter(max(r["cites_per_year"], floor), y + jitter, s=48,
                       color=COLORS[r["status"]], edgecolor="white", linewidth=1.5, zorder=3)
        t = sec_rows[0]["threshold"]
        ax.plot([t, t], [y - 0.35, y + 0.35], color=INK, linewidth=1.5, linestyle="--", zorder=2)
    import textwrap
    ax.set_yticks(range(len(sections)),
                  [textwrap.fill(f"{s} (n={sum(r['section'] == s for r in rows)})", 32)
                   for s in reversed(sections)], color=INK)
    style_axes(ax)
    frac = cfg["median_fraction"]
    rule = "their section median" if frac == 1 else f"{frac:.0%} of their section median"
    ax.set_xlabel(f"Citations per year (OpenAlex, {year})\npapers {cfg['min_age_years']}+ years old "
                  f"are discarded below {rule}", color=INK2, fontsize=16)
    ax.set_title("Citations per year by section (README and archive)", loc="left", color=INK, fontsize=19)
    legend(ax, {r["status"] for r in rows},
           "Section median (threshold)" if frac == 1 else f"Threshold ({frac:.0%} of section median)")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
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
    fig, ax = plt.subplots(figsize=(12, 5.5))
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
        ax.annotate(f"{year}: {ys[-1]:,}\n(year to date)", (xs[-1], ys[-1]), xytext=(-14, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=14, color=INK2)
    ax.set_title("Citations received per year by papers in the list and archive",
                 loc="left", color=INK, fontsize=19)
    ax.set_ylabel("Citations", color=INK2, fontsize=16)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel(f"Year (citations from OpenAlex, retrieved {dt.date.today().isoformat()})",
                  color=INK2, fontsize=16)
    ticks = [y for y in xs if (xs[-1] - y) % 2 == 0]  # every other year, ending at the latest
    ax.set_xticks(ticks, [str(y) for y in ticks])

    fig.savefig(fig_dir / "growth.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--readme", default=ROOT / "README.md", type=Path)
    ap.add_argument("--archive", default=ROOT / "ARCHIVE.md", type=Path)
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
    if args.archive.exists():
        entries += [{**e, "source": "ARCHIVE"} for e in parse_entries(args.archive.read_text().splitlines())]
    print(f"Found {n_readme} papers in {args.readme.name} and {len(entries) - n_readme} in "
          f"{args.archive.name}" + ("" if args.offline else "; querying OpenAlex..."))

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

    # Threshold per section = median_fraction x the median citations/year of ALL papers
    # in that section: README and ARCHIVE, every age, datasets included.
    medians = section_medians(rows)
    for n, row in enumerate(rows, 1):
        row["section_median"] = medians.get(row["section"])
        row["threshold"] = (round(cfg["median_fraction"] * row["section_median"], 2)
                            if row["section_median"] is not None else None)
        row["status"] = classify(row, cfg, args.year)
        row["exempt_reason"] = exemption(row, cfg) if row["status"] == "exempt" else ""
        print(f"  [{n:>3}/{len(rows)}] {row['status']:<10} {str(row['citations']):>6}  {row['title'][:70]}")
    print("\nSection thresholds "
          f"({cfg['median_fraction']:.0%} of the median citations/year of all papers in the section):")
    for sec, med in medians.items():
        print(f"  {cfg['median_fraction'] * med:7.2f}  (median {med:7.2f})  {sec}")

    args.out.mkdir(exist_ok=True)
    cols = ["source", "section", "subsection", "year", "venue", "model", "first_author", "title", "url",
            "citations", "age_years", "cites_per_year", "section_median", "threshold", "status", "exempt_reason",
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

    cand = [r for r in rows if r["status"] == "discard" and r["source"] == "README"]
    with open(args.out / "candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["decision", "reason"] + cols + ["line"], extrasaction="ignore")
        w.writeheader()
        w.writerows({**r, "decision": "remove",
                     "reason": f"{r['cites_per_year']} citations/year < threshold {r['threshold']}"}
                    for r in cand)

    back = [r for r in rows if r["source"] == "ARCHIVE" and r["cites_per_year"] is not None
            and r["cites_per_year"] >= r["threshold"]]
    for r in back:
        print(f"NOTE: archived paper is now at or above its threshold ({r['cites_per_year']} >= "
              f"{r['threshold']}); consider restoring it: {r['title']}")

    plot(rows, cfg, args.year, args.out / "figures")
    plot_growth(growth, args.year, args.out / "figures")

    dups = {}
    for r in rows:
        if r["openalex_id"]:
            dups.setdefault(r["openalex_id"], []).append(r["title"])
    for titles in (t for t in dups.values() if len(t) > 1):
        print("\nNOTE: these README entries are the same OpenAlex work (e.g., preprint and published "
              "version); citations are counted once in growth.csv:\n  - " + "\n  - ".join(titles))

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
        for name in ("citations.csv", "candidates.csv", "growth.csv", "config.json"):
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
