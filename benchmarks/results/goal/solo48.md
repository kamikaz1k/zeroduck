# Two engines on complete analytical passes

Each comparison has one ZeroLang reader and DuckDB 2.0.1 on the same eight Apple VM CPUs. A fresh reader runs each query and the DuckDB process persists through each direction. Every measured pass appears, including guest reads. The warmup in each direction checks answers and sets the initial ordering. All output and timing audits are rerun before calculating the table.

Speeds compare each reader to the DuckDB timings in that study. Each suite has its own paired DuckDB observations. The different ZeroLang builds did not execute in the same rounds. The original 14 and the four additions are subsets of a full pass. A positive gap means excess milliseconds over half of DuckDB by summed medians. The time cut applies to the median pass ratio.

| Reader | Subset | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [v47 · soloFirst47](soloFirst47.md) | All | 2.105× | 1.889× | 4,395.3 | 8,303.9 | +243.3 | 2.097× | 9/16 | 0.0% |
| [direct-index-next · soloFirst48](soloFirst48.md) | All | 2.559× | 2.109× | 3,930.2 | 8,289.1 | -214.3 | 2.225× | 10/16 | 0.0% |
| [direct-index-next · soloNext48](soloNext48.md) | All | 2.573× | 2.124× | 3,841.8 | 8,159.2 | -237.7 | 2.295× | 10/16 | 0.0% |
| [v47 · soloNext47](soloNext47.md) | All | 2.450× | 2.006× | 3,854.3 | 7,731.8 | -11.6 | 1.875× | 8/16 | 6.2% |

## Pooled by reader

| Reader | Subset | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 | All | 2.263× | 1.968× | 4,103.2 | 8,074.0 | +66.2 | 2.088× | 17/32 | 0.0% |
| v47 | Forward | 2.037× | 1.914× | 4,312.6 | 8,254.1 | +185.5 | 1.918× | 8/16 | 4.1% |
| v47 | Reverse | 2.626× | 2.010× | 3,952.0 | 7,943.2 | -19.6 | 2.097× | 9/16 | 0.0% |
| v47 | ZeroLang first | 2.526× | 1.971× | 4,174.3 | 8,228.0 | +60.3 | 2.165× | 9/16 | 0.0% |
| v47 | DuckDB first | 2.056× | 1.891× | 4,223.2 | 7,984.3 | +231.1 | 1.918× | 8/16 | 4.1% |
| v47 | Original 14 | 2.364× | 1.995× | 2,508.1 | 5,003.4 | +6.3 | 2.073× | 17/32 | 0.0% |
| v47 | Added four | 1.943× | 1.925× | 1,595.1 | 3,070.6 | +59.8 | 1.758× | 10/32 | 12.1% |
| direct-index-next | All | 2.563× | 2.117× | 3,874.5 | 8,201.5 | -226.3 | 2.282× | 20/32 | 0.0% |
| direct-index-next | Forward | 2.410× | 1.995× | 4,580.8 | 9,137.9 | +11.9 | 2.320× | 10/16 | 0.0% |
| direct-index-next | Reverse | 2.724× | 2.325× | 3,286.4 | 7,640.2 | -533.7 | 2.171× | 10/16 | 0.0% |
| direct-index-next | ZeroLang first | 2.468× | 2.129× | 3,818.3 | 8,128.0 | -245.7 | 2.307× | 10/16 | 0.0% |
| direct-index-next | DuckDB first | 2.652× | 2.105× | 4,105.0 | 8,640.7 | -215.4 | 2.171× | 10/16 | 0.0% |
| direct-index-next | Original 14 | 2.698× | 2.239× | 2,379.3 | 5,328.1 | -284.8 | 2.483× | 21/32 | 0.0% |
| direct-index-next | Added four | 2.142× | 1.922× | 1,495.2 | 2,873.3 | +58.5 | 2.049× | 17/32 | 0.0% |

## Which engine ran the preceding list?

Each pass reverses the previous engine order. The first engine follows its own list. The second engine follows its competitor. These are medians of separate sets of passes. Counters include the rest of the guest. Guest reads may be served by the host cache.

| Study reader | Engine | Preceding | Passes | Wall ms | CPU ms | Guest MiB | Major faults |
|---|---|---|---:|---:|---:|---:|---:|
| v47 | ZeroLang | Same | 16 | 5,066.4 | 31,051.5 | 1,737.6 | 1,270.0 |
| v47 | ZeroLang | Other | 16 | 4,730.2 | 28,040.6 | 1,750.2 | 1,045.0 |
| v47 | DuckDB | Same | 16 | 8,943.0 | 67,422.3 | 3,199.4 | 2.5 |
| v47 | DuckDB | Other | 16 | 8,903.8 | 64,543.9 | 3,184.1 | 20.0 |
| direct-index-next | ZeroLang | Same | 16 | 4,176.3 | 24,260.5 | 1,833.9 | 817.5 |
| direct-index-next | ZeroLang | Other | 16 | 4,913.8 | 29,256.9 | 1,852.9 | 660.0 |
| direct-index-next | DuckDB | Same | 16 | 10,106.1 | 76,414.0 | 3,099.5 | 1.0 |
| direct-index-next | DuckDB | Other | 16 | 8,194.0 | 61,316.7 | 3,382.2 | 21.0 |

## v47 query budgets

| Reader | Subset | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 | Q6 distinct phrases | 1.194× | 1.286× | 381.4 | 490.5 | +136.1 | 1.194× | 9/32 | 40.3% |
| v47 | Q15 engine and phrase ranking | 1.612× | 1.605× | 496.5 | 796.8 | +98.1 | 1.612× | 9/32 | 19.4% |
| v47 | Q13 phrase ranking | 1.539× | 1.707× | 393.3 | 671.2 | +57.7 | 1.539× | 11/32 | 23.1% |
| v47 | Q9 distinct users by region | 1.640× | 1.724× | 387.9 | 668.9 | +53.5 | 1.640× | 10/32 | 18.0% |
| v47 | SF10 lineitem | 1.461× | 1.438× | 146.8 | 211.2 | +41.2 | 1.461× | 11/32 | 27.0% |
| v47 | Title nonempty | 1.752× | 1.642× | 94.5 | 155.3 | +16.9 | 1.752× | 12/32 | 12.4% |
| v47 | NYC taxi | 1.810× | 1.811× | 42.0 | 76.0 | +4.0 | 1.810× | 15/32 | 9.5% |
| v47 | Hits regions | 1.571× | 1.499× | 9.5 | 14.3 | +2.4 | 1.571× | 13/32 | 21.4% |
| v47 | Q5 distinct users | 1.806× | 1.997× | 218.7 | 436.9 | +0.3 | 1.806× | 14/32 | 9.7% |
| v47 | Q37 URL ranking | 2.092× | 2.067× | 37.0 | 76.5 | -1.2 | 2.092× | 19/32 | 0.0% |
| v47 | Model nonempty | 3.447× | 3.514× | 2.1 | 7.2 | -1.6 | 3.447× | 30/32 | 0.0% |
| v47 | Q38 Title ranking | 2.532× | 2.533× | 18.2 | 46.1 | -4.8 | 2.532× | 24/32 | 0.0% |
| v47 | Q2 count | 7.373× | 5.123× | 7.5 | 38.6 | -11.8 | 7.373× | 31/32 | 0.0% |
| v47 | URL nonempty | 2.549× | 2.647× | 44.4 | 117.4 | -14.3 | 2.549× | 20/32 | 0.0% |
| v47 | Q8 grouped count | 8.390× | 9.180× | 5.1 | 46.6 | -18.2 | 8.390× | 32/32 | 0.0% |
| v47 | Q11 distinct users by model | 2.604× | 2.628× | 75.6 | 198.7 | -23.7 | 2.604× | 21/32 | 0.0% |
| v47 | Q14 distinct users by phrase | 2.068× | 2.214× | 635.1 | 1,406.3 | -68.0 | 2.068× | 16/32 | 0.0% |
| v47 | Q21 URL contains | 2.458× | 2.362× | 1,107.6 | 2,615.8 | -200.3 | 2.458× | 21/32 | 0.0% |

## direct-index-next query budgets

| Reader | Subset | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| direct-index-next | Q15 engine and phrase ranking | 1.621× | 1.404× | 575.2 | 807.7 | +171.4 | 1.621× | 12/32 | 18.9% |
| direct-index-next | Q9 distinct users by region | 1.932× | 1.739× | 350.6 | 609.9 | +45.7 | 1.932× | 16/32 | 3.4% |
| direct-index-next | SF10 lineitem | 1.584× | 1.588× | 151.2 | 240.0 | +31.1 | 1.584× | 12/32 | 20.8% |
| direct-index-next | Title nonempty | 1.826× | 1.504× | 94.2 | 141.7 | +23.4 | 1.826× | 14/32 | 8.7% |
| direct-index-next | NYC taxi | 1.586× | 1.370× | 55.8 | 76.5 | +17.6 | 1.586× | 13/32 | 20.7% |
| direct-index-next | Q37 URL ranking | 2.014× | 1.722× | 41.6 | 71.6 | +5.8 | 2.014× | 16/32 | 0.0% |
| direct-index-next | Hits regions | 1.939× | 1.608× | 9.5 | 15.3 | +1.9 | 1.939× | 15/32 | 3.0% |
| direct-index-next | Model nonempty | 3.063× | 3.152× | 2.0 | 6.2 | -1.1 | 3.063× | 28/32 | 0.0% |
| direct-index-next | Q38 Title ranking | 2.596× | 2.557× | 17.0 | 43.5 | -4.7 | 2.596× | 21/32 | 0.0% |
| direct-index-next | Q13 phrase ranking | 2.090× | 2.052× | 344.8 | 707.5 | -9.0 | 2.090× | 18/32 | 0.0% |
| direct-index-next | URL nonempty | 3.030× | 2.618× | 38.6 | 101.1 | -11.9 | 3.030× | 22/32 | 0.0% |
| direct-index-next | Q2 count | 7.678× | 6.707× | 6.7 | 44.9 | -15.8 | 7.678× | 31/32 | 0.0% |
| direct-index-next | Q8 grouped count | 9.812× | 11.182× | 4.6 | 51.8 | -21.3 | 9.812× | 31/32 | 0.0% |
| direct-index-next | Q11 distinct users by model | 2.790× | 2.614× | 74.4 | 194.6 | -22.9 | 2.790× | 23/32 | 0.0% |
| direct-index-next | Q6 distinct phrases | 2.117× | 2.263× | 299.2 | 676.9 | -39.3 | 2.117× | 18/32 | 0.0% |
| direct-index-next | Q5 distinct users | 2.854× | 2.461× | 171.5 | 422.0 | -39.5 | 2.854× | 22/32 | 0.0% |
| direct-index-next | Q14 distinct users by phrase | 2.409× | 2.549× | 494.9 | 1,261.2 | -135.7 | 2.409× | 23/32 | 0.0% |
| direct-index-next | Q21 URL contains | 2.635× | 2.388× | 1,142.7 | 2,729.2 | -221.9 | 2.635× | 21/32 | 0.0% |

[Audit and calculation](../../vm/solo_summary.py)
