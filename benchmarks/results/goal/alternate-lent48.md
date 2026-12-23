# direct-lend, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.014× | 770.3 | 1430.0 | 1.856× | +55.3 | 2.078× | 7/12 | -26.2 |
| A | All | direct-lend | 1.946× | 816.3 | 1430.0 | 1.752× | +101.3 | 1.907× | 4/12 | +39.3 |
| B | All | v47 | 1.963× | 671.6 | 1169.3 | 1.741× | +87.0 | 1.703× | 3/12 | +100.8 |
| B | All | direct-lend | 2.013× | 653.2 | 1169.3 | 1.790× | +68.6 | 1.779× | 4/12 | +68.4 |
| Both | All | v47 | 1.948× | 719.4 | 1190.3 | 1.655× | +124.2 | 1.835× | 10/24 | +55.6 |
| Both | All | direct-lend | 1.981× | 686.6 | 1190.3 | 1.734× | +91.4 | 1.854× | 8/24 | +55.5 |

## Paired change from v47

direct-lend won 12 of 24 passes, with a median ratio of 1.001× and a paired time saving of -0.9 ms. 3 passes crossed 2× in the favorable direction and 5 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 22.42 | 50.21 | 22.78 | 0.972× | 1.037× | 1.034× | 2.300× | 13/24 | -2.32 |
| Users by agent | 20.55 | 46.88 | 23.02 | 0.907× | 0.959× | 0.951× | 2.154× | 9/24 | -0.42 |
| Users by language | 22.88 | 53.83 | 22.54 | 1.054× | 1.048× | 1.054× | 2.591× | 14/24 | -4.38 |
| Users by campaign source | 9.66 | 14.01 | 10.25 | 0.925× | 1.028× | 1.001× | 1.445× | 12/24 | +3.25 |
| Top titles by users | 163.77 | 362.03 | 167.49 | 1.006× | 0.968× | 0.972× | 2.281× | 11/24 | -13.53 |
| Country and OS | 22.14 | 27.02 | 21.49 | 0.942× | 0.953× | 0.953× | 1.230× | 10/24 | +7.98 |
| Minor version and OS | 28.82 | 29.39 | 29.43 | 1.046× | 0.923× | 1.003× | 0.910× | 13/24 | +14.73 |
| Original URL and search engine | 153.30 | 130.30 | 138.44 | 0.996× | 0.976× | 0.976× | 0.878× | 11/24 | +73.29 |
| Distinct original URLs | 101.24 | 116.94 | 87.72 | 1.046× | 1.197× | 1.110× | 1.265× | 15/24 | +29.25 |
| Distinct titles | 116.40 | 160.13 | 105.55 | 0.902× | 1.053× | 1.011× | 1.546× | 12/24 | +25.49 |
| Distinct campaigns | 2.22 | 8.71 | 2.24 | 0.985× | 0.962× | 0.980× | 3.828× | 10/24 | -2.11 |
| Distinct client addresses | 11.73 | 36.78 | 11.71 | 1.043× | 1.022× | 1.043× | 3.155× | 13/24 | -6.68 |
| Referer contains www. | 37.43 | 121.09 | 36.36 | 1.003× | 0.952× | 0.970× | 3.348× | 11/24 | -24.19 |
| Original URL starts with https:// | 6.81 | 32.98 | 7.57 | 1.091× | 0.876× | 0.954× | 4.373× | 12/24 | -8.92 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 809.8 | 1852.0 | 980.6 | 0.826× | 1.889× | +54.6 | 4.72 / 12.62 / 6.48 | 0.0 / 1.8 / 0.0 |
| A2 | 201 | 1045.0 | 2214.8 | 1677.8 | 0.623× | 1.320× | +570.4 | 6.55 / 14.60 / 10.83 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 1490.8 | 4190.0 | 1068.8 | 1.395× | 3.920× | -1026.2 | 10.07 / 29.58 / 6.82 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 2255.0 | 3103.1 | 1387.5 | 1.625× | 2.237× | -164.1 | 15.25 / 20.33 / 8.60 | 0.0 / 6.1 / 0.0 |
| A5 | 210 | 718.7 | 1321.2 | 1335.9 | 0.538× | 0.989× | +675.2 | 4.37 / 9.11 / 8.45 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 638.7 | 1333.3 | 759.1 | 0.841× | 1.756× | +92.4 | 3.85 / 8.73 / 4.90 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 731.8 | 1140.9 | 592.7 | 1.235× | 1.925× | +22.3 | 4.45 / 7.67 / 3.74 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 2139.4 | 1878.3 | 765.5 | 2.795× | 2.454× | -173.6 | 13.44 / 12.99 / 4.82 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 1082.6 | 1063.6 | 934.8 | 1.158× | 1.138× | +403.0 | 6.94 / 7.04 / 6.15 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 850.9 | 1983.3 | 607.7 | 1.400× | 3.264× | -383.9 | 5.47 / 12.97 / 3.87 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 604.2 | 1342.9 | 910.6 | 0.664× | 1.475× | +239.1 | 3.69 / 8.92 / 5.90 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 711.8 | 1472.5 | 760.2 | 0.936× | 1.937× | +23.9 | 4.10 / 10.07 / 4.93 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 679.0 | 1209.1 | 703.3 | 0.965× | 1.719× | +98.8 | 4.03 / 8.05 / 4.46 | 0.0 / 5.0 / 0.0 |
| B2 | 210 | 720.8 | 1507.8 | 630.3 | 1.144× | 2.392× | -123.6 | 4.44 / 10.18 / 3.94 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 798.6 | 1132.3 | 1588.5 | 0.503× | 0.713× | +1022.3 | 4.66 / 7.37 / 10.73 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 558.0 | 2654.8 | 811.7 | 0.688× | 3.271× | -515.7 | 3.43 / 18.24 / 4.91 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 651.9 | 1210.9 | 872.7 | 0.747× | 1.388× | +267.3 | 3.97 / 8.23 / 5.74 | 0.0 / 1.5 / 0.0 |
| B6 | 012 | 848.3 | 1100.6 | 632.6 | 1.341× | 1.740× | +82.3 | 5.07 / 7.20 / 4.00 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 630.1 | 1154.1 | 607.5 | 1.037× | 1.900× | +30.5 | 3.87 / 7.51 / 3.77 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 953.5 | 1042.8 | 601.9 | 1.584× | 1.733× | +80.5 | 6.30 / 6.95 / 3.77 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 678.4 | 1102.4 | 945.4 | 0.718× | 1.166× | +394.2 | 4.17 / 7.49 / 5.77 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 659.8 | 1693.8 | 783.2 | 0.842× | 2.163× | -63.7 | 4.05 / 11.49 / 4.94 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 995.7 | 1231.2 | 561.8 | 1.772× | 2.191× | -53.7 | 6.54 / 8.26 / 3.53 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 985.6 | 1130.2 | 621.5 | 1.586× | 1.819× | +56.4 | 6.25 / 7.59 / 3.96 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-lent48-a.csv) · [Reverse](alternate-lent48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-lent48-a-load](alternate-lent48-a-load.csv) | 903 | 921 | 2,416 | 12 | 70,733 | 73,239 | [Before](alternate-lent48-a-load-start.txt) · [After](alternate-lent48-a-load-end.txt) |
| [alternate-lent48-b-load](alternate-lent48-b-load.csv) | 130 | 0 | 1,159 | 7 | 30,399 | 30,060 | [Before](alternate-lent48-b-load-start.txt) · [After](alternate-lent48-b-load-end.txt) |
