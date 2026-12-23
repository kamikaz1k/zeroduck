# ZeroDuck thread draft

These posts and figures use the original positional v47 comparison.
The later SQL comparison uses identical statements on both engines.
Keep the two sets of numbers separate.

Copy the text blocks in order. The attachment suggestions and alt text
below stay outside the posts. The repository is private. Only include
a link to the article once it is readable by the intended audience.

## 1

```text
1/8 I built ZeroDuck with Codex and ZeroLang to see how fast I could query Parquet on one Apple Silicon Mac.

On 18 selected queries repeated after warmup, it reached 2.13× DuckDB 2.0.1’s speed by summed medians and 2.70× by geometric mean. Back to back, it was 1.98×.
```

## 2

```text
2/8 Same files, same 8-vCPU Linux ARM64 VM. ZeroDuck ran specialized operators in a fresh process. DuckDB ran SQL in an open CLI with 8 threads.

We checked all 864 pairs. Summed speedup was 1.86× with DuckDB first and 2.32× with ZeroDuck first. Each led off 432 times.
```

## 3

```text
3/8 A grouped count on nearly 100 million rows took 3.44 ms at the median. How?

The compressed column was under 1 MB. Parquet stored 97.8 million rows in 168,524 runs. If the same ID appears 5,000 times in a row, you can add 5,000 to its counter in one step.
```

## 4

```text
4/8 The biggest speedup saved just 28 ms. The biggest time saving came from searching URLs for “google”.

That one query saved 1.30 s, or 38.4% of the total gain. Leave it out and the summed speedup drops from 2.13× to 1.85×. Your query mix matters.
```

## 5

```text
5/8 To find “google”, test the first and last bytes at many positions at once. If “goggle” slips through, try the third byte next time. Every survivor gets an exact check.

In the final CPU profile, 86% of samples landed in Snappy decompression. Search took 9.6%.
```

## 6

```text
6/8 Exact distinct counts get tricky across cores. If two workers see the same user search for the same phrase, adding their counts can double count that user.

We route equal pairs to one partition and check both fields. We compared all 6,019,102 phrase groups.
```

## 7

```text
7/8 What can we prove? ZeroLang produced 34 proof receipts, including checks on run counting, byte equality and search bounds. The solvers rejected 13 deliberately wrong claims.

Whole-reader verification is open. Use only trusted files.
```

## 8

```text
8/8 Back to back, ZeroDuck reached 2× in 78 of 168 passes. Another 14 queries gave 1.71× at the median.

Two identical copies scored 1.94× and 2.08× against the same DuckDB runs. That’s my cue to freeze the code and try a different machine and workload.
```

## Attachments and suggested alt text

| Post | Image | Alt text |
| --- | --- | --- |
| 1 | [Headline](figures/01-headline.png) | Summed query medians were 3.005 s for ZeroDuck and 6.404 s for DuckDB. The 2.13× ratio counts elapsed time. The 2.70× geometric mean weights queries equally. |
| 2 | [All queries](figures/02-all-queries.png) | Median paired speedups for 18 selected queries. Grouped count leads at 8.97×. Five queries fall below 2×, with engine and phrase ranking lowest at 1.41×. |
| 4 | [Time saved](figures/03-time-saved.png) | URL search saved 1,304.4 ms, users by phrase 682.1 ms, engine and phrase ranking 223.9 ms, and grouped count 28.1 ms. |
| 8 | [Complete passes](figures/04-complete-passes.png) | For the same 18 queries, ZeroDuck lost 13 passes, won 77 below 2× and reached 2× on 78. Another 14 queries split 14, 148 and 42 over 204 passes. |

## If someone asks about scope

- The 18 include 12 adaptations on all 100 ClickBench files, three smaller string scans and three projected aggregate workloads. The additional 14 use different queries on overlapping data.
- Times include returning output. This experiment used different query interfaces. ZeroDuck's newer SQL frontend handles all 18 measured statements.
- The 34 receipts correspond to 32 specifications. Two standalone kernels each have two proofs. Some reader ranges have separate proofs by input length.
- The [writeup](README.md) explains the assumptions. [Methods](method.md) and [numbers](queries.csv) give the calculations.
