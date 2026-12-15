# Selection and Pruning Policy

An awesome list should hold the best work, not every paper. This file describes one rule that decides both which papers from the field go into [README.md](README.md) and which go to the [archive](archive/). Nothing is deleted outright.

The rule is meant to keep good work, including work that takes time to be noticed. Papers get three years before citations are judged, a paper must fall well below the field in two reviews in a row before it leaves, and the archive is checked every year so papers can come back.

## Rule

The same rule applies to papers already in the list and to papers found in the field (see [Bars](#bars) for how the field is collected).

1. **Before 2020: kept.** Papers published before 2020 stay in the README. They were picked as established work, and the field search starts in 2020.
2. **Under 3 years old: not judged.** Citations in the first years say little about a paper's value. Papers younger than 3 years (published in the review year or the two years before) go into the README by hand if they are on-topic and have public code, and are first judged in the review of the year they turn 3.
3. **3 years and older: judged on citations,** against on-topic papers from the same section and publication year ("the median" below). There are two bars:
   - **Entry bar, 80% of the median.** A paper from the field enters the README, and an archived paper returns, when its total citations reach this bar.
   - **Exit bar, 50% of the median.** A README paper leaves only when it is below this bar in two yearly reviews in a row. The first time, it gets a warning (a strike, recorded in `pruning/strikes.csv`).

   A paper between the bars stays where it is. A section-year with fewer than 5 on-topic papers has no bars, and its papers pass.
4. **Public code.** A paper that passes goes into the README only if it has public code. One without code goes to the archive with the reason `no public code found`, and comes back when code is found. Review papers (`Survey/Review papers`, set in `code_exempt_sections` in `pruning/config.json`) don't need code.
5. **Exemptions.** Datasets are never pruned (see [Exemptions](#exemptions)).

Papers that fail the citation rule go to the archive whether or not they have code. The script marks README papers for removal; a maintainer can overrule any of them before they are archived. Settings are in `pruning/config.json`: `grace_years` (3), `entry_fraction` (0.8), `exit_fraction` (0.5) and `exit_reviews` (2).

## Exemptions

**Datasets are never pruned.** The `Databases` section of the README is outside the pruning process entirely, and any paper that releases a dataset, database, benchmark, spectral library or atlas is exempt, however few citations it has.

There are no other automatic exemptions: tools, surveys and baselines have to pass on citations like any other paper. A reviewer can still overrule a discard by setting its `decision` to `keep` in `candidates.csv`, with a reason.

In `pruning/config.json`:

- `exempt_title_keywords`: titles containing *dataset*, *database*, *benchmark*, *library*, *libraries* or *atlas* are exempt.
- `not_exempt`: corrections for keyword false positives, e.g., a method paper whose title mentions its "training dataset".
- `exempt_sections` and `exempt`: whole sections or named papers to exempt. Both are empty.

## Bars

The list is curated, so its own papers are a poor baseline: a median taken over them alone is high, and judging the list against itself would prune strong papers. Each paper is compared with the field instead.

> **median = the median citations of on-topic papers from the same section and publication year, in the target venues**
>
> **entry bar = 80% × median; exit bar = 50% × median**

**Field search.** `scripts/build_reference.py` queries OpenAlex for every section and writes `pruning/reference.csv`. Settings are under `reference` in `pruning/config.json`:

- **Target venues:** Nature Methods, Nat. Commun., Nat. Mach. Intell., Nat. Biotechnol., Anal. Chem., JASMS, J. Cheminform., JCIM, Bioinformatics, Brief. Bioinform., J. Chromatogr. A, PLoS Comput. Biol., NeurIPS, ICML, ICLR, AAAI, IJCAI and KDD. A paper counts if any of its OpenAlex locations is one of these venues.
- **Years:** 2020 to the review year.
- **Search terms per section:** the section's topic must appear in the title, and the ML or mass spectrometry context in the title or abstract. ML venues skip the ML-context check, because many of their records have no abstract. Small molecular representation learning is limited to geometric and graph models of molecules. Titles mentioning peptides, proteomics, proteins, glycans, antibodies, crystals or materials are dropped.

**Screening.** Keyword search is noisy, so every paper it finds is screened by hand in `pruning/screening.csv`: `on_topic` (`yes`/`no`) and, for on-topic papers, the README `section`, `subsection` and `group` it belongs in. On-topic means a method for small-molecule mass spectrometry or chromatography that fits the section (for formula and peak annotation, computational methods without ML count too), or, for representation learning, a general graph or geometric model of molecules. Proteomics, imaging, microbial typing, IR/UV/NMR, process optimization, molecule generation, docking and single-property applications are off-topic. The report lists reference papers that have not been screened yet.

**Medians.** The pool for a section and year is the list's own papers from target venues (README and archive) plus the on-topic screened papers. Off-topic papers do not count. Papers of the same age have had the same time to collect citations, so total citations are compared directly.

**Known gaps.** OpenAlex indexes some conference papers only as arXiv preprints (e.g., DimeNet, DimeNet++, SphereNet), and title search misses papers whose titles don't name the topic. Several section-years have fewer than 5 on-topic papers, so they have no bars yet.

**Why these settings.** In this field, the order among papers from the same year changes a lot in their first two years and much less afterwards, so three years is a fair first look. Separate bars keep a paper near the line from moving in and out every year. Citations from recent years alone were tried as a way to rescue slow starters, but they tracked total citations so closely that they changed nothing; a late riser comes back through the yearly check of the archive instead.

Each run sorts every paper into one of these groups, shown in `pruning/figures/overview.png`:

| Group | Meaning |
| --- | --- |
| Discarded (yellow) | archived below its entry bar, or marked for removal after a second review below its exit bar |
| Warned once (red) | in the README, below its exit bar in this review only |
| No public code (violet) | passes on citations, archived for lack of public code |
| Kept (blue) | 3 years or older and in the README |
| Before 2020 (always kept, dark blue) | published before 2020 |
| Dataset (always kept, aqua) | releases a dataset, database, benchmark, library or atlas |
| Under 3 years (gray) | not judged yet (in the README, or archived awaiting judgment) |

<img src="./pruning/figures/overview.png" width="700">

The script prints the bars for each section and year, warns about README papers below their exit bar, and notes any archived paper that now clears its entry bar. `citations.csv` records each paper's same-year median (`section_median`), the number of papers behind it (`reference_n`), its `entry_bar` and `exit_bar`.

**History.** The first review on 2026-12-14 used an earlier rule (the median of the list's own papers) and archived 9 papers. All 9 passed the field-based rule and were restored the same day.

The same day, the rule was applied to the field for the first time: 610 papers from the target venues (2020–2025) were screened, and 190 were on-topic. Of these, 101 passed and had code (or were reviews) and were added to the README. 17 passed but had no public code, and 72 fell below their threshold; those 89 went to the archive. Three README papers fell below their threshold and were archived too (3DGCL, DeepGCN-RT, PPGB_MS2). `pruning/selection.csv` records each on-topic paper's citations, threshold, result and code link.

On 2026-12-15 the rule changed to the current one (3-year grace period, entry and exit bars). Under it, the three papers archived the day before were restored (3DGCL and DeepGCN-RT are above their exit bars; PPGB_MS2 is under 3 years old), and the 36 archived 2024–2025 papers that had fallen below the old threshold were relabeled `awaiting judgment`: they are judged from 2027 and 2028, and their code has not been checked yet. All 95 judged README papers clear their exit bars (or have no bars), so no paper has a strike.

## Citation source

Use one source for every paper and record the date of the lookup, because counts differ between Google Scholar, Semantic Scholar, and OpenAlex.

- The script uses [OpenAlex](https://openalex.org/), which is free and needs no API key. It looks each paper up by DOI and by title and keeps the better-cited match, because a preprint and its published version are sometimes separate records.
- Google Scholar gives higher counts but has no official API. Do not mix it with the others.

## Process

The scripts need Python 3 and `matplotlib` (`pip install matplotlib`). Without an API key, OpenAlex gives a small free daily budget shared by everyone on your IP address, enough for roughly one full run a day. For a budget of your own, get a [free key](https://help.openalex.org/api/authentication/) and `export OPENALEX_API_KEY=...`.

1. **Collect and report.** First rebuild the reference set, so its citation counts are from the same day:
   ```bash
   python scripts/build_reference.py
   python scripts/citation_report.py
   ```
   Screen any new reference papers the report lists in `pruning/screening.csv` and run the report again.
   This writes to `pruning/`:
   - `citations.csv`: every paper in `README.md` and the archive (`source` column) with its citations, citations/year, same-year reference median, entry and exit bars and status (`discard`, `strike`, `no code`, `keep`, `before`, `exempt`, `too new`, `not found`);
   - `strikes.csv`: README papers that were below their exit bar, with the review years they were below in. The report updates it on every run; it is the memory behind "two reviews in a row", so commit it with each review;
   - `candidates.csv`: the papers in `README.md` to discard, with `decision` set to `remove` and the `reason` filled in;
   - `figures/overview.png`: one row per section showing the citations/year of every paper, colored by status;
   - `growth.csv` and `figures/growth.png`: the total citations the papers in the list received in each calendar year, to show how the field is growing. Paper counts are left out because the list is curated, not a full count of the field. A preprint and its published version are often one OpenAlex record; the script warns when two entries match the same record and counts its citations once.

   To try different bars without querying OpenAlex again, edit `pruning/config.json` and run `python scripts/citation_report.py --offline`.
   If some lookups fail (OpenAlex rate limit), run `python scripts/citation_report.py --fill-missing`, which only queries the papers that have no count yet.
   Add `--snapshot` to save a dated record in `pruning/history/<date>/`: the CSVs, `config.json` and the overview plot as `overview_<date>.png`.
2. **Check papers marked `not found`** in `citations.csv` by hand.
3. **Review.** Check `candidates.csv`. To overrule a discard for this review, set its `decision` to `keep` and replace the `reason`. `candidates.csv` is rewritten on every run, so to keep a paper in future reviews too, add it to `exempt` in `pruning/config.json` with a reason.
4. **Archive, don't delete.**
   ```bash
   python scripts/archive_pruned.py --dry-run   # preview
   python scripts/archive_pruned.py
   ```
   This moves every row marked `remove` from `README.md` to `archive/<year>.csv`, the file for its publication year, with its section, subsection, citations, the exit bar it fell below, the reason and its verbatim README line. It refuses to move any paper that is exempt under `config.json`, even if it is marked `remove`.
5. **Add papers from the field.** On-topic papers from `screening.csv` that are 3 years or older and clear their entry bar go into the README if they have public code; the rest go to `archive/<year>.csv` with the reason (`below entry bar` or `no public code found`). Younger on-topic papers are added by hand if they have code; otherwise they can be kept in the archive as `awaiting judgment`.
6. **Lay out long sections.**
   ```bash
   python scripts/layout_readme.py --dry-run   # preview
   python scripts/layout_readme.py
   ```
   Small molecular representation learning is a large field of its own, so in each of its groups the README shows the best-known papers first and collapses the rest into a "More papers" block. A paper stays in view if it was published before 2020, is at most one year old (too new to rank), has at least 3× the median citations of same-topic papers from its year, or is listed in `always_show`. That list pins classic models that OpenAlex undercounts because it indexes them only as arXiv preprints (DimeNet, DimeNet++, GemNet, SphereNet). Settings are under `collapse` in `pruning/config.json`. The script reads `citations.csv`, so run it after the report, and again after archiving or adding papers. It only moves lines. Pruning treats papers inside and outside the "More papers" block the same.
7. **One pull request per review.** Put `candidates.csv` and any overrules in the PR description, so the reasoning stays in the history.

## Schedule

Review once a year. Each review judges every paper from 2020 up to three years before the review year (in 2026: 2020–2023), so each year's papers are first judged three years later. Two reviews in a row means two consecutive yearly reviews; if a year is skipped, a paper's strike count starts again.

## Restoring a paper

If an archived paper now clears its entry bar (the report notes it), or its code has been released, move its line back to `README.md` and delete its row from `archive/<year>.csv` in a pull request that gives the reason. Rows that came from the README keep their verbatim line in the `line` column.
