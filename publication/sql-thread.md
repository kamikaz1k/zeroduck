# ZeroDuck from SQL text

These drafts use the [SQL comparison](../benchmarks/results/sql/README.md).
The [positional thread](thread.md) has its own measurements. Keep each
thread with its corresponding charts. The repository is private.

## 1

```text
1/7 I built ZeroDuck with Codex and ZeroLang to query Parquet. On 18 selected analytical queries it reached 2.06× DuckDB 2.0.1 by summed median time, or 2.70× by geometric mean.

Both engines received the same SQL. Parsing, planning and CSV output were timed.
```

[Chart 1](figures/sql/01-headline.png) · Alt text — The 18 median times
sum to 2.832 seconds for ZeroDuck and 5.844 for DuckDB in an eight-vCPU
Linux ARM64 VM on one Apple Silicon Mac.

## 2

```text
2/7 Local files on one Apple Silicon Mac, 8 vCPUs in a Linux guest, after warmup. DuckDB ran in a resident CLI with 8 threads. ZeroDuck launched a new process per query.

All 864 pairs matched the saved answers. ZeroDuck won 840. At the median it won all 18, with 13 above 2×.
```

[Chart 2](figures/sql/02-all-queries.png) · Alt text — The median of 48
paired speedups for each query ranges from 1.41× for Q15 to 8.54× for Q8.

## 3

```text
3/7 The biggest ratio and the biggest time saving came from different places.

Counting grouped ad IDs ran 8.54× as fast and saved 27 ms. Searching URLs for “google” ran 3.50× as fast and saved 1.14 s. Remove that one search and the summed result drops to 1.785×.
```

[Chart 3](figures/sql/03-time-saved.png) · Alt text — Q21 alone contributes
37.8% of the 3.012 seconds saved across the 18 medians.

## 4

```text
4/7 One win came from Parquet itself. Most ad IDs occurred in compressed runs. If a run contains 5,000 copies of the same ID, the reader can test the ID once and add 5,000 to that group.

That shortcut needs the right NULL and filter conditions.
```

## 5

```text
5/7 SQL exposed a subtle cost. A query grouping users by region has to keep a NULL region. The extra condition blocked a dictionary shortcut and a shared worker path.

After restoring the page shortcut, fixing how workers copied the filter cut Q9 from 493 to 285 ms.
```

## 6

```text
6/7 Two solvers agreed on seven local ZeroLang proofs. One checks when dropping a redundant NULL test preserves the answer on a fully defined page.

Allow a NULL and the solver finds a counterexample. The whole reader remains unverified.
```

## 7

```text
7/7 Back to back, the same 18 reached 2.37× at the median. A three-engine test with our old reader in the rotation gave 1.97×. A different set of 14 queries reached 1.66× back to back.

This is a specialized Parquet reader with a SQL subset. The mix matters.
```

[Chart 4](figures/sql/04-complete-passes.png) · Alt text — In the
two-engine runs, 9 of 12 lists of the original 18 reached 2×.
Three of 16 lists of the other 14 reached 2×.

## Rebuilding the media

Install Pillow 13 and run `python3 publication/sql_figures.py --package`
from the project root. It audits the raw runs and writes the charts under
`publication/figures/sql`. The archive in `output/ZeroDuck-SQL-media.zip`
contains the posts, image descriptions, charts and data tables. From
the extracted ZIP run `python3 sql_recalculate.py` to recalculate the
ratios with Python 3.10 or newer. No external packages are needed.
