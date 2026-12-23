# The same six engines before and after a host load spike

Both studies used the same guest, executables, files, 18 queries, process lifetimes and ordering. Each ran all 2,592 timed calls and checked every answer. A and B reverse both query and seat order. Each reader runs two lists per block. Session shutdown is charged to the last query before exit. Each comparison to DuckDB uses DuckDB from its own run. No calls or blocks were removed.

Load is the Mac’s one-minute load average sampled at five-second intervals, including the start and end. It measures the whole host. Guest CPU, kernel time and disk activity include every process in the guest cgroup during a call. They exclude final shutdown. Other host activity, caching and paging can all change between runs. These measurements cannot isolate the effect of any one Mac process.

| Run | Order | Minimum | Median | Peak |
|---|---|---:|---:|---:|
| [Original](idleMain48-a-load.csv) | A | 14.91 | 21.06 | 202.60 |
| [Original](idleMain48-b-load.csv) | B | 19.48 | 93.90 | 364.03 |
| [Repeat](idleRepeat48-a-load.csv) | A | 12.67 | 23.81 | 30.60 |
| [Repeat](idleRepeat48-b-load.csv) | B | 17.86 | 22.56 | 35.78 |

## All passes

Times are median complete passes in milliseconds. Summed uses the sum of per-query medians. Median pass uses the paired ratio of whole-list totals. The last column counts actual passes reaching 2×.

| Run | Order | Reader | Wall ms | CPU ms | Kernel ms | Reads MiB | Summed | Median pass | Reached |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Original](idleMain48.md) | A | duck | 12363.70 | 92394.89 | 29457.54 | 3231.7 | — | — | — |
| [Repeat](idleRepeat48.md) | A | duck | 13539.43 | 102138.62 | 31576.38 | 3338.2 | — | — | — |
| [Original](idleMain48.md) | A | v47 | 5040.48 | 32509.83 | 8693.04 | 2240.5 | 2.408× | 2.546× | 8/12 |
| [Repeat](idleRepeat48.md) | A | v47 | 8275.02 | 52260.46 | 17805.72 | 2608.2 | 1.919× | 1.958× | 6/12 |
| [Original](idleMain48.md) | A | channel-hard | 5717.62 | 35956.22 | 8967.30 | 2375.0 | 2.171× | 2.382× | 8/12 |
| [Repeat](idleRepeat48.md) | A | channel-hard | 7506.55 | 51322.43 | 14196.63 | 1971.5 | 1.930× | 1.895× | 6/12 |
| [Original](idleMain48.md) | A | channel-keys | 6175.20 | 37215.49 | 7989.35 | 2495.8 | 2.196× | 2.002× | 6/12 |
| [Repeat](idleRepeat48.md) | A | channel-keys | 8072.48 | 48779.91 | 12967.96 | 2760.9 | 1.826× | 1.696× | 5/12 |
| [Original](idleMain48.md) | A | channel-advice | 5500.43 | 34728.89 | 8424.22 | 2584.8 | 2.179× | 2.587× | 9/12 |
| [Repeat](idleRepeat48.md) | A | channel-advice | 8646.26 | 56251.77 | 17452.36 | 2510.0 | 1.638× | 1.563× | 4/12 |
| [Original](idleMain48.md) | A | channel-idle | 5338.12 | 32969.95 | 6074.13 | 2585.9 | 2.445× | 2.662× | 10/12 |
| [Repeat](idleRepeat48.md) | A | channel-idle | 4668.04 | 29497.63 | 6839.05 | 2519.8 | 2.854× | 3.160× | 11/12 |
| [Original](idleMain48.md) | B | duck | 15136.05 | 112333.59 | 34543.91 | 2965.7 | — | — | — |
| [Repeat](idleRepeat48.md) | B | duck | 14766.06 | 107628.38 | 36471.92 | 3065.0 | — | — | — |
| [Original](idleMain48.md) | B | v47 | 5602.64 | 35709.23 | 6997.62 | 973.2 | 2.619× | 3.077× | 7/12 |
| [Repeat](idleRepeat48.md) | B | v47 | 4797.46 | 30566.97 | 7456.78 | 834.4 | 2.611× | 2.633× | 8/12 |
| [Original](idleMain48.md) | B | channel-hard | 5685.15 | 34769.82 | 8032.26 | 985.2 | 2.574× | 2.662× | 9/12 |
| [Repeat](idleRepeat48.md) | B | channel-hard | 5489.13 | 32694.61 | 7647.41 | 893.0 | 2.474× | 2.792× | 8/12 |
| [Original](idleMain48.md) | B | channel-keys | 4704.06 | 27295.34 | 6884.45 | 1114.3 | 2.840× | 2.560× | 11/12 |
| [Repeat](idleRepeat48.md) | B | channel-keys | 5847.09 | 35737.14 | 8463.87 | 1344.3 | 2.330× | 2.541× | 8/12 |
| [Original](idleMain48.md) | B | channel-advice | 5951.95 | 31811.05 | 7436.98 | 1383.0 | 2.411× | 2.304× | 8/12 |
| [Repeat](idleRepeat48.md) | B | channel-advice | 5995.74 | 36736.57 | 8948.25 | 1304.7 | 2.208× | 2.229× | 7/12 |
| [Original](idleMain48.md) | B | channel-idle | 3926.13 | 23560.06 | 4847.64 | 988.5 | 3.056× | 2.614× | 9/12 |
| [Repeat](idleRepeat48.md) | B | channel-idle | 6643.89 | 42433.06 | 7401.99 | 1124.8 | 2.148× | 2.371× | 9/12 |
| [Original](idleMain48.md) | Both | duck | 13536.64 | 102053.27 | 33376.05 | 3070.8 | — | — | — |
| [Repeat](idleRepeat48.md) | Both | duck | 14226.74 | 106339.96 | 33329.63 | 3095.9 | — | — | — |
| [Original](idleMain48.md) | Both | v47 | 5583.47 | 35357.41 | 7555.02 | 1418.9 | 2.461× | 2.825× | 15/24 |
| [Repeat](idleRepeat48.md) | Both | v47 | 5805.17 | 39173.49 | 10797.19 | 1432.0 | 2.292× | 2.116× | 14/24 |
| [Original](idleMain48.md) | Both | channel-hard | 5685.15 | 35265.22 | 8515.67 | 1543.2 | 2.383× | 2.428× | 17/24 |
| [Repeat](idleRepeat48.md) | Both | channel-hard | 6645.54 | 42678.42 | 9786.65 | 1314.1 | 2.268× | 2.449× | 14/24 |
| [Original](idleMain48.md) | Both | channel-keys | 5631.58 | 34046.12 | 7692.72 | 1774.2 | 2.392× | 2.523× | 17/24 |
| [Repeat](idleRepeat48.md) | Both | channel-keys | 6521.07 | 38610.23 | 10872.91 | 1769.0 | 2.145× | 2.145× | 13/24 |
| [Original](idleMain48.md) | Both | channel-advice | 5630.53 | 34728.89 | 7436.98 | 2218.3 | 2.294× | 2.461× | 17/24 |
| [Repeat](idleRepeat48.md) | Both | channel-advice | 7817.59 | 48680.78 | 13074.37 | 1600.5 | 2.019× | 1.689× | 11/24 |
| [Original](idleMain48.md) | Both | channel-idle | 4968.48 | 29211.19 | 5443.95 | 1915.7 | 2.547× | 2.661× | 19/24 |
| [Repeat](idleRepeat48.md) | Both | channel-idle | 5593.99 | 31533.86 | 7158.74 | 1762.9 | 2.589× | 2.485× | 20/24 |

## Matched sessions and memory inheritance

Every entry adds two consecutive passes by one engine in a block. The comparison matches side, block, seat and reader across runs. Values above one mean the same reader was faster on the repeat. The rightmost columns compare idle record exclusion with the same executable flow requesting normal inheritance instead. This comparison uses each run’s own groups.

| Order | Block | DuckDB | v47 | Idle | Advice / idle original | Advice / idle repeat |
|---|---:|---:|---:|---:|---:|---:|
| A | 1 | 0.829× | 0.501× | 0.499× | 1.394× | 0.969× |
| A | 2 | 1.047× | 0.447× | 1.333× | 0.915× | 2.312× |
| A | 3 | 0.939× | 0.628× | 1.444× | 1.357× | 2.599× |
| A | 4 | 0.616× | 0.485× | 0.921× | 0.973× | 1.839× |
| A | 5 | 0.728× | 1.522× | 1.034× | 1.174× | 1.561× |
| A | 6 | 2.063× | 0.768× | 1.073× | 0.776× | 1.106× |
| B | 1 | 2.855× | 0.838× | 0.722× | 2.432× | 1.078× |
| B | 2 | 1.913× | 1.244× | 0.398× | 4.114× | 0.691× |
| B | 3 | 0.981× | 0.814× | 1.402× | 0.792× | 1.341× |
| B | 4 | 0.898× | 1.419× | 0.710× | 1.125× | 1.389× |
| B | 5 | 0.444× | 1.571× | 0.572× | 1.265× | 0.769× |
| B | 6 | 0.966× | 0.669× | 0.818× | 1.047× | 1.032× |
| Median | All | 0.953× | 0.791× | 0.869× | 1.149× | 1.224× |

## Changes by query

Medians in milliseconds. Percent change is the change in each engine’s own median from the original to the repeat. A negative value means less time.

| Query | DuckDB first | Repeat | Change | v47 first | Repeat | Change | Idle first | Repeat | Change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 112.09 | 141.54 | +26.3% | 46.86 | 59.06 | +26.0% | 49.52 | 66.07 | +33.4% |
| Hits regions | 18.85 | 23.50 | +24.6% | 8.42 | 9.11 | +8.2% | 8.36 | 9.45 | +13.1% |
| SF10 lineitem | 316.30 | 341.52 | +8.0% | 135.36 | 154.09 | +13.8% | 142.64 | 157.86 | +10.7% |
| Q2 count | 53.33 | 56.30 | +5.6% | 5.16 | 7.54 | +46.3% | 6.46 | 6.76 | +4.6% |
| Q8 grouped count | 53.88 | 52.04 | -3.4% | 4.44 | 5.77 | +29.9% | 5.16 | 5.71 | +10.7% |
| URL nonempty | 181.44 | 178.41 | -1.7% | 30.20 | 68.67 | +127.4% | 36.78 | 47.47 | +29.1% |
| Title nonempty | 225.16 | 307.96 | +36.8% | 75.27 | 136.01 | +80.7% | 73.95 | 125.86 | +70.2% |
| Model nonempty | 7.43 | 11.68 | +57.1% | 1.78 | 2.34 | +31.4% | 1.69 | 1.76 | +3.8% |
| Q37 URL ranking | 86.98 | 124.81 | +43.5% | 35.43 | 46.26 | +30.6% | 41.95 | 42.48 | +1.3% |
| Q38 Title ranking | 49.05 | 56.33 | +14.9% | 16.04 | 21.70 | +35.3% | 16.86 | 20.17 | +19.6% |
| Q5 distinct users | 542.87 | 598.44 | +10.2% | 179.15 | 272.81 | +52.3% | 183.30 | 195.41 | +6.6% |
| Q6 distinct phrases | 854.87 | 858.73 | +0.5% | 342.62 | 533.69 | +55.8% | 319.60 | 320.67 | +0.3% |
| Q13 phrase ranking | 869.35 | 1036.46 | +19.2% | 370.35 | 429.85 | +16.1% | 359.85 | 345.18 | -4.1% |
| Q21 URL contains | 3500.30 | 4077.70 | +16.5% | 1257.02 | 1271.36 | +1.1% | 1469.92 | 1405.73 | -4.4% |
| Q9 distinct users by region | 878.04 | 852.90 | -2.9% | 445.44 | 493.14 | +10.7% | 472.07 | 514.19 | +8.9% |
| Q11 distinct users by model | 216.45 | 232.78 | +7.5% | 99.22 | 128.97 | +30.0% | 75.92 | 100.78 | +32.8% |
| Q14 distinct users by phrase | 1877.58 | 1701.08 | -9.4% | 829.02 | 926.74 | +11.8% | 526.75 | 667.47 | +26.7% |
| Q15 engine and phrase ranking | 1078.89 | 1233.73 | +14.4% | 557.14 | 617.84 | +10.9% | 497.15 | 557.59 | +12.2% |

[First study](idleMain48.md) · [Repeat](idleRepeat48.md) · [Calculation](../../vm/load_repeat.py)
