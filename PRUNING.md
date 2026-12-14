# Pruning Policy

An awesome list should hold the best work, not every paper. This file describes how older papers with little impact are moved from [README.md](README.md) to [ARCHIVE.md](ARCHIVE.md). Nothing is deleted outright.

## Rule

A paper is **discarded** (moved to the archive) when all three conditions hold:

1. **Old enough.** It was published at least 5 years before the review date. Newer papers have not had time to collect citations.
2. **Low impact for its age.** Its citations per year (total citations ÷ years since publication) fall below its section's median (see [Thresholds](#thresholds)).
3. **Not exempt.** None of the exemptions below apply.

The script marks these papers for removal; a maintainer can overrule any of them before they are archived.

## Exemptions

**Datasets are never pruned.** The `Databases` section of the README is outside the pruning process entirely, and any paper that releases a dataset, database, benchmark, spectral library or atlas is exempt, however few citations it has.

There are no other automatic exemptions: tools, surveys and baselines have to pass on citations like any other paper. A reviewer can still overrule a discard by setting its `decision` to `keep` in `candidates.csv`, with a reason.

In `pruning/config.json`:

- `exempt_title_keywords`: titles containing *dataset*, *database*, *benchmark*, *library*, *libraries* or *atlas* are exempt.
- `not_exempt`: corrections for keyword false positives, e.g., a method paper whose title mentions its "training dataset".
- `exempt_sections` and `exempt`: whole sections or named papers to exempt. Both are empty.

## Thresholds

Raw citation counts are not comparable across sections. A general GNN paper (e.g., SchNet, DimeNet) collects far more citations than a chromatography or CCS-prediction paper of the same quality. So each section's threshold comes from its own citation level:

> **threshold = the median citations/year of all papers in the section**

The median is taken over **every paper in the section** that has a citation count: papers in `README.md` and papers already moved to `ARCHIVE.md`, recent papers and datasets included. Because archived papers stay in the calculation, pruning does not raise the median: discarding the lower half of a section one year does not make the bar higher the next year.

Each run sorts every paper into one of four groups, shown in `pruning/figures/overview.png`:

| Group | Meaning |
| --- | --- |
| Reviewed and discarded (yellow) | 5+ years old and below the section median; already in `ARCHIVE.md`, or marked for removal |
| Reviewed and kept (blue) | 5+ years old and at or above the section median |
| Dataset (never pruned, aqua) | releases a dataset, database, benchmark, library or atlas |
| Too new to review (gray) | younger than 5 years |

If an archived paper later rises above its section median, the script prints a note suggesting it be restored.

The threshold is `median_fraction` × the median, with `median_fraction: 1.0` in `pruning/config.json`. Each run prints the median and threshold for every section and writes them to `citations.csv` (`section_median`, `threshold`).

Thresholds from the first review (2026-12-14):

| Section | Median citations/year (threshold) |
| --- | ---: |
| Survey/Review papers | 36.75 |
| Discussions in databases | 71.50 |
| Small molecular representation learning | 100.92 |
| Mass spectrometry-related properties prediction | 28.19 |
| Mass spectra representation learning and matching | 21.67 |
| Mass spectra peak annotation/assignment | 42.83 |
| Chemical formula prediction from mass spectra | 35.00 |
| De novo molecular structure elucidation from MS/MS spectra | 47.50 |
| Machine learning in small molecules chromatography | 9.55 |

## Citation source

Use one source for every paper and record the date of the lookup, because counts differ between Google Scholar, Semantic Scholar, and OpenAlex.

- The script uses [OpenAlex](https://openalex.org/), which is free and needs no API key. It looks each paper up by DOI and by title and keeps the better-cited match, because a preprint and its published version are sometimes separate records.
- Google Scholar gives higher counts but has no official API. Do not mix it with the others.

## Process

The scripts need Python 3 and `matplotlib` (`pip install matplotlib`). Without an API key, OpenAlex gives a small free daily budget shared by everyone on your IP address, enough for roughly one full run a day. For a budget of your own, get a [free key](https://help.openalex.org/api/authentication/) and `export OPENALEX_API_KEY=...`.

1. **Collect and report.**
   ```bash
   python scripts/citation_report.py
   ```
   This writes to `pruning/`:
   - `citations.csv`: every paper in `README.md` and `ARCHIVE.md` (`source` column) with its citations, citations/year, section median, threshold and status (`discard`, `keep`, `exempt`, `too new`, `not found`);
   - `candidates.csv`: the papers in `README.md` to discard, with `decision` set to `remove` and the `reason` filled in;
   - `figures/overview.png`: one row per section showing the citations/year of every paper against the section's threshold.
   - `growth.csv` and `figures/growth.png`: the total citations the papers in the list received in each calendar year, to show how the field is growing. Paper counts are left out because the list is curated, not a full count of the field. A preprint and its published version are often one OpenAlex record; the script warns when two entries match the same record and counts its citations once.

   To try a different `median_fraction` without querying OpenAlex again, edit `pruning/config.json` and run `python scripts/citation_report.py --offline`.
   If some lookups fail (OpenAlex rate limit), run `python scripts/citation_report.py --fill-missing`, which only queries the papers that have no count yet.
   Add `--snapshot` to save a dated record in `pruning/history/<date>/`: the CSVs, `config.json` and the overview plot as `overview_<date>.png`.
2. **Check papers marked `not found`** in `citations.csv` by hand.
3. **Review.** Check `candidates.csv`. To overrule a discard for this review, set its `decision` to `keep` and replace the `reason`. `candidates.csv` is rewritten on every run, so to keep a paper in future reviews too, add it to `exempt` in `pruning/config.json` with a reason.
4. **Archive, don't delete.**
   ```bash
   python scripts/archive_pruned.py --dry-run   # preview
   python scripts/archive_pruned.py
   ```
   This moves every row marked `remove` from `README.md` to `ARCHIVE.md` without changing the text, under the same section and subsection headings. It refuses to move any paper that is exempt under `config.json`, even if it is marked `remove`.
5. **One pull request per review.** Put `candidates.csv` and any overrules in the PR description, so the reasoning stays in the history.

## Schedule

Review once a year. Each review uses that year's date for the age and citations/year calculations.

## Restoring a paper

If a paper was archived but has since become important (cited more, or adopted as a baseline), move it back to `README.md` in a pull request that gives the reason.
