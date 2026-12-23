# Two CLI candidates on the same complete passes

Compare `direct-index-next` (A, labeled table in each CSV) with `direct-lend` (B) and DuckDB 2.0.1. Each reader starts a new process per query. The DuckDB process stays open for a direction. Warmup precedes measurement. The shell timing and result checks are identical to those of the v47 studies. All 12 passes per direction are included here. These calls never enter the v47 control pool.

Geometric gives equal weight to within-query paired median speedups. Summed divides independent per-query median totals. The gap is the summed reader time minus half the summed DuckDB time in milliseconds. Median pass compares paired totals for the whole list.

In the comparison tables, values over one favor B. Forward and reverse are medians of paired ratios by order. Saved time is the median difference in ms, CPU uses guest-wide CPU time, and reads counts calls with positive guest reads for A, B and DuckDB. All rows are included even when the difference in code does not affect a query.

## 18 queries · [Forward](help-compare48-expanded-a.csv) · [Reverse](help-compare48-expanded-b.csv)

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | A | 2.361× | 1.829× | 5203.63 | 9519.75 | +443.75 | 1.602× | 3/12 |
| Forward | B | 2.629× | 2.105× | 4521.60 | 9519.75 | -238.27 | 1.809× | 5/12 |
| Reverse | A | 2.632× | 2.199× | 3900.52 | 8577.89 | -388.43 | 2.097× | 7/12 |
| Reverse | B | 2.534× | 2.042× | 4200.49 | 8577.89 | -88.46 | 1.832× | 4/12 |
| Both | A | 2.533× | 2.083× | 4285.74 | 8927.44 | -177.98 | 1.901× | 10/24 |
| Both | B | 2.534× | 2.115× | 4220.54 | 8927.44 | -243.18 | 1.826× | 9/24 |

| Query | Forward | Reverse | A / B | B wins | Saved ms | CPU | DuckDB / A | DuckDB / B | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 0.999× | 0.919× | 0.955× | 11/24 | -199.32 | 0.950× | 1.901× | 1.826× | 351 / 354 / 352 |
| Help observed | 1.347× | 1.007× | 1.096× | 13/24 | +34.01 | 1.146× | 1.472× | 1.679× | 18 / 15 / 8 |
| Remaining | 1.113× | 0.918× | 0.961× | 11/24 | -129.24 | 0.965× | 1.995× | 1.967× | 333 / 339 / 344 |
| NYC taxi | 1.127× | 1.468× | 1.290× | 14/24 | +9.94 | 1.155× | 1.493× | 2.171× | 21 / 24 / 24 |
| Hits regions | 1.324× | 1.352× | 1.352× | 17/24 | +2.58 | 1.019× | 1.972× | 2.174× | 22 / 23 / 24 |
| SF10 lineitem | 1.552× | 1.402× | 1.552× | 15/24 | +74.19 | 1.228× | 1.549× | 2.080× | 23 / 24 / 24 |
| Q2 count | 1.482× | 1.124× | 1.356× | 14/24 | +1.64 | 1.126× | 8.144× | 8.563× | 17 / 13 / 11 |
| Q8 grouped count | 1.011× | 0.783× | 0.885× | 11/24 | -0.60 | 0.985× | 11.127× | 9.600× | 7 / 8 / 12 |
| URL nonempty | 1.018× | 1.027× | 1.027× | 12/24 | +1.24 | 0.925× | 3.799× | 2.845× | 24 / 23 / 24 |
| Title nonempty | 0.777× | 1.263× | 1.077× | 12/24 | +6.37 | 1.001× | 2.136× | 1.787× | 23 / 23 / 24 |
| Model nonempty | 0.887× | 0.732× | 0.767× | 10/24 | -0.49 | 0.943× | 3.599× | 3.296× | 21 / 22 / 14 |
| Q37 URL ranking | 1.197× | 0.827× | 0.959× | 11/24 | -1.35 | 0.944× | 2.065× | 2.502× | 13 / 17 / 21 |
| Q38 Title ranking | 1.355× | 0.867× | 1.055× | 13/24 | +0.92 | 1.075× | 2.697× | 3.070× | 21 / 21 / 23 |
| Q5 distinct users | 1.248× | 1.228× | 1.248× | 15/24 | +43.16 | 1.283× | 2.695× | 2.908× | 13 / 17 / 10 |
| Q6 distinct phrases | 1.347× | 1.007× | 1.096× | 13/24 | +34.01 | 1.146× | 1.472× | 1.679× | 18 / 15 / 8 |
| Q13 phrase ranking | 1.244× | 0.950× | 1.071× | 12/24 | +19.75 | 1.014× | 1.706× | 1.475× | 14 / 16 / 15 |
| Q21 URL contains | 1.104× | 0.956× | 1.067× | 13/24 | +74.23 | 1.006× | 1.975× | 2.152× | 24 / 24 / 24 |
| Q9 distinct users by region | 1.002× | 0.900× | 0.925× | 10/24 | -21.95 | 0.973× | 2.007× | 1.872× | 24 / 23 / 24 |
| Q11 distinct users by model | 1.037× | 0.817× | 0.903× | 10/24 | -8.67 | 0.904× | 2.438× | 2.187× | 24 / 22 / 22 |
| Q14 distinct users by phrase | 0.853× | 0.800× | 0.800× | 8/24 | -111.99 | 0.839× | 2.656× | 1.761× | 18 / 15 / 24 |
| Q15 engine and phrase ranking | 1.187× | 0.845× | 0.902× | 11/24 | -57.63 | 0.937× | 1.574× | 1.600× | 24 / 24 / 24 |

Help observed includes just the queries with at least one acquired page in the earlier [independent worker measurements](lend48-work.md). Actual involvement can vary between calls.

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [help-compare48-expanded-a-load](help-compare48-expanded-a-load.csv) | 2,689 | 1,722 | 42,110 | 54 | 443,839 | 438,253 | [Before](help-compare48-expanded-a-load-start.txt) · [After](help-compare48-expanded-a-load-end.txt) |
| [help-compare48-expanded-b-load](help-compare48-expanded-b-load.csv) | 2,833 | 2,532 | 36,151 | 41 | 334,658 | 328,961 | [Before](help-compare48-expanded-b-load-start.txt) · [After](help-compare48-expanded-b-load-end.txt) |
## 14 queries · [Forward](help-compare48-other-a.csv) · [Reverse](help-compare48-other-b.csv)

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | A | 1.976× | 1.769× | 666.72 | 1179.46 | +76.99 | 1.590× | 2/12 |
| Forward | B | 2.067× | 1.921× | 613.93 | 1179.46 | +24.20 | 1.844× | 5/12 |
| Reverse | A | 1.957× | 1.738× | 619.35 | 1076.16 | +81.27 | 1.622× | 2/12 |
| Reverse | B | 2.038× | 1.912× | 562.89 | 1076.16 | +24.81 | 1.827× | 5/12 |
| Both | A | 1.963× | 1.725× | 635.78 | 1096.61 | +87.48 | 1.596× | 4/24 |
| Both | B | 2.058× | 1.863× | 588.73 | 1096.61 | +40.42 | 1.844× | 10/24 |

| Query | Forward | Reverse | A / B | B wins | Saved ms | CPU | DuckDB / A | DuckDB / B | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 1.084× | 1.099× | 1.084× | 17/24 | +48.20 | 1.044× | 1.596× | 1.844× | 1 / 2 / 4 |
| Help observed | 1.135× | 1.198× | 1.148× | 16/24 | +26.50 | 1.028× | 1.214× | 1.512× | 0 / 1 / 0 |
| Remaining | 1.082× | 1.074× | 1.082× | 16/24 | +33.87 | 1.094× | 1.929× | 1.991× | 1 / 1 / 4 |
| Users by OS | 1.046× | 1.047× | 1.047× | 16/24 | +0.79 | 1.051× | 2.209× | 2.471× | 0 / 0 / 0 |
| Users by agent | 1.027× | 1.039× | 1.039× | 15/24 | +0.65 | 1.035× | 2.179× | 2.586× | 0 / 0 / 0 |
| Users by language | 1.063× | 1.099× | 1.099× | 16/24 | +1.81 | 1.059× | 2.722× | 2.816× | 0 / 0 / 0 |
| Users by campaign source | 1.225× | 1.134× | 1.143× | 16/24 | +1.19 | 1.072× | 1.536× | 1.509× | 0 / 0 / 0 |
| Top titles by users | 0.986× | 1.107× | 1.045× | 16/24 | +5.93 | 1.051× | 2.274× | 2.262× | 0 / 0 / 1 |
| Country and OS | 1.093× | 0.975× | 1.021× | 13/24 | +0.36 | 1.008× | 1.238× | 1.257× | 0 / 0 / 1 |
| Minor version and OS | 1.126× | 1.020× | 1.046× | 15/24 | +1.00 | 1.050× | 1.190× | 1.006× | 0 / 0 / 0 |
| Original URL and search engine | 1.009× | 1.063× | 1.063× | 13/24 | +6.34 | 1.003× | 0.990× | 1.052× | 1 / 1 / 2 |
| Distinct original URLs | 1.280× | 1.173× | 1.257× | 17/24 | +20.61 | 1.015× | 0.996× | 1.291× | 0 / 1 / 0 |
| Distinct titles | 1.023× | 1.126× | 1.034× | 15/24 | +3.82 | 0.937× | 1.523× | 1.615× | 0 / 0 / 0 |
| Distinct campaigns | 1.000× | 1.094× | 1.032× | 13/24 | +0.06 | 1.048× | 3.344× | 3.987× | 0 / 0 / 0 |
| Distinct client addresses | 1.049× | 1.009× | 1.022× | 13/24 | +0.26 | 1.023× | 2.828× | 2.694× | 0 / 0 / 0 |
| Referer contains www. | 0.990× | 0.979× | 0.990× | 11/24 | -0.31 | 0.982× | 2.877× | 3.185× | 0 / 0 / 0 |
| Original URL starts with https:// | 0.844× | 1.057× | 0.958× | 11/24 | -0.24 | 0.953× | 4.597× | 4.181× | 0 / 0 / 0 |

Help observed includes just the queries with at least one acquired page in the earlier [independent worker measurements](lend48-work.md). Actual involvement can vary between calls.

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [help-compare48-other-a-load](help-compare48-other-a-load.csv) | 516 | 592 | 2,334 | 8 | 41,889 | 40,653 | [Before](help-compare48-other-a-load-start.txt) · [After](help-compare48-other-a-load-end.txt) |
| [help-compare48-other-b-load](help-compare48-other-b-load.csv) | 138 | 0 | 1,183 | 9 | 27,998 | 27,402 | [Before](help-compare48-other-b-load-start.txt) · [After](help-compare48-other-b-load-end.txt) |

[Driver](../../vm/compare_lists.py) · [Signatures](help-compare48-comparison.sha256)

