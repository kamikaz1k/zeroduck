# Distance to the goal across matched v47 controls

Each complete pass contributes one installed reader and one DuckDB result, even when the third executable is a copy. The two workloads have separate totals. Only audited three-engine runs appear here. Each measured pass has equal weight within its workload. No pilot or trial result is pooled.

Geometric weights each query equally using its paired median speedup. Summed divides independent per-query median totals. A pass compares actual totals in a round. With DuckDB fixed, reducing every observed v47 time by the same fraction would reach a median 2× at a cut of max(0, 1 − median pass speedup / 2). This is a scale estimate.

Positive gaps are milliseconds above half the DuckDB time. The individual query gaps add up to the summed gap before rounding. The median gap uses whole passes and can differ. Min and max give the range of per-study query gaps. Studies short counts those with a positive gap.

## 18 queries · 168 complete passes

| Control series | Geometric | Summed | v47 ms | DuckDB ms | Summed gap ms | Median pass | At 2× | Median gap ms | Time cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | 2.569× | 1.963× | 4,397.45 | 8,630.54 | +82.18 | 1.979× | 78/168 | +56.74 | 1.0% |
| [controllists47](controllists47.md) | 2.581× | 1.942× | 4,106.29 | 7,973.10 | +119.74 | 1.888× | 11/24 | +376.50 | 5.6% |
| [directlists48](directlists48.md) | 2.371× | 1.885× | 4,368.38 | 8,233.73 | +251.52 | 1.729× | 8/24 | +627.77 | 13.6% |
| [freshlists47](freshlists47.md) | 2.365× | 2.015× | 4,385.76 | 8,835.21 | -31.84 | 1.955× | 10/24 | +112.12 | 2.3% |
| [main-lend48](main-lend48.md) | 2.920× | 1.958× | 4,261.09 | 8,344.00 | +89.09 | 2.040× | 13/24 | -106.92 | 0.0% |
| [main-lent48](main-lent48.md) | 2.791× | 2.418× | 5,515.56 | 13,336.09 | -1,152.49 | 2.288× | 14/24 | -1,364.10 | 0.0% |
| [prefetchagain48](prefetchagain48.md) | 2.633× | 2.035× | 4,477.17 | 9,110.02 | -77.83 | 1.999× | 12/24 | +6.16 | 0.0% |
| [prefetchlists48](prefetchlists48.md) | 2.568× | 1.903× | 4,330.71 | 8,243.39 | +209.01 | 1.747× | 10/24 | +624.19 | 12.6% |

| Query | v47 ms | DuckDB ms | Median paired | Gap ms | At 2× | Studies short | Min gap ms | Max gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q9 distinct users by region | 432.26 | 619.00 | 1.598× | +122.76 | 59/168 | 7/7 | +25.80 | +182.83 |
| Q13 phrase ranking | 428.21 | 680.35 | 1.623× | +88.04 | 63/168 | 5/7 | -94.96 | +159.89 |
| Q6 distinct phrases | 351.70 | 564.06 | 1.582× | +69.67 | 42/168 | 7/7 | +16.40 | +188.76 |
| Q15 engine and phrase ranking | 545.47 | 1,004.12 | 1.792× | +43.41 | 76/168 | 6/7 | -37.14 | +159.58 |
| Title nonempty | 106.91 | 183.19 | 1.867× | +15.32 | 80/168 | 7/7 | +1.01 | +43.00 |
| SF10 lineitem | 153.79 | 286.93 | 1.873× | +10.33 | 75/168 | 5/7 | -24.17 | +32.49 |
| Hits regions | 9.89 | 17.97 | 2.051× | +0.90 | 87/168 | 4/7 | -2.25 | +2.10 |
| Model nonempty | 2.02 | 7.16 | 3.632× | -1.56 | 150/168 | 0/7 | -2.43 | -1.07 |
| NYC taxi | 51.49 | 106.82 | 2.508× | -1.92 | 100/168 | 2/7 | -12.33 | +14.65 |
| Q11 distinct users by model | 89.04 | 190.84 | 2.077× | -6.38 | 87/168 | 3/7 | -38.56 | +5.12 |
| Q37 URL ranking | 38.61 | 91.54 | 2.239× | -7.16 | 101/168 | 0/7 | -7.31 | -2.20 |
| Q38 Title ranking | 17.23 | 50.14 | 2.828× | -7.84 | 131/168 | 0/7 | -11.41 | -4.89 |
| URL nonempty | 51.00 | 136.35 | 2.844× | -17.18 | 107/168 | 0/7 | -33.14 | -5.76 |
| Q2 count | 6.91 | 55.46 | 8.474× | -20.82 | 159/168 | 0/7 | -24.41 | -17.52 |
| Q8 grouped count | 4.76 | 60.69 | 12.580× | -25.58 | 167/168 | 0/7 | -30.68 | -20.67 |
| Q5 distinct users | 180.61 | 475.58 | 2.549× | -57.18 | 111/168 | 0/7 | -103.33 | -26.04 |
| Q14 distinct users by phrase | 675.55 | 1,469.35 | 2.163× | -59.12 | 90/168 | 1/7 | -218.15 | +39.09 |
| Q21 URL contains | 1,251.99 | 2,631.01 | 2.245× | -63.51 | 101/168 | 4/7 | -1,103.80 | +94.37 |

## 14 queries · 204 complete passes

| Control series | Geometric | Summed | v47 ms | DuckDB ms | Summed gap ms | Median pass | At 2× | Median gap ms | Time cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | 1.943× | 1.694× | 593.64 | 1,005.34 | +90.97 | 1.713× | 42/204 | +84.50 | 14.4% |
| [alternate-again48](alternate-again48.md) | 1.970× | 1.642× | 598.35 | 982.65 | +107.02 | 1.669× | 6/24 | +105.66 | 16.6% |
| [alternate-control47](alternate-control47.md) | 1.868× | 1.603× | 701.62 | 1,124.36 | +139.44 | 1.637× | 1/12 | +137.88 | 18.2% |
| [alternate-counter48](alternate-counter48.md) | 1.916× | 1.681× | 623.08 | 1,047.26 | +99.45 | 1.624× | 3/24 | +119.25 | 18.8% |
| [alternate-direct-list48](alternate-direct-list48.md) | 1.973× | 1.767× | 577.85 | 1,020.86 | +67.42 | 1.788× | 5/24 | +60.63 | 10.6% |
| [alternate-lend48](alternate-lend48.md) | 1.908× | 1.665× | 588.26 | 979.55 | +98.48 | 1.682× | 0/24 | +100.81 | 15.9% |
| [alternate-lent48](alternate-lent48.md) | 1.948× | 1.655× | 719.37 | 1,190.30 | +124.21 | 1.835× | 10/24 | +55.57 | 8.3% |
| [alternate-prefetch-list48](alternate-prefetch-list48.md) | 2.015× | 1.710× | 567.84 | 971.23 | +82.23 | 1.819× | 7/24 | +49.65 | 9.0% |
| [alternate-quiet48](alternate-quiet48.md) | 1.939× | 1.763× | 532.14 | 938.20 | +63.04 | 1.744× | 5/24 | +67.28 | 12.8% |
| [alternate-sign48](alternate-sign48.md) | 1.905× | 1.666× | 562.49 | 936.87 | +94.06 | 1.670× | 5/24 | +97.95 | 16.5% |

| Query | v47 ms | DuckDB ms | Median paired | Gap ms | At 2× | Studies short | Min gap ms | Max gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original URL and search engine | 110.93 | 108.99 | 1.000× | +56.43 | 5/204 | 9/9 | +46.33 | +88.15 |
| Distinct original URLs | 82.21 | 100.52 | 1.213× | +31.95 | 11/204 | 9/9 | +26.48 | +42.76 |
| Distinct titles | 93.89 | 139.07 | 1.469× | +24.36 | 27/204 | 9/9 | +16.73 | +37.58 |
| Minor version and OS | 26.27 | 24.82 | 0.979× | +13.86 | 8/204 | 9/9 | +12.22 | +16.08 |
| Country and OS | 21.16 | 24.80 | 1.222× | +8.76 | 13/204 | 9/9 | +7.36 | +10.51 |
| Users by campaign source | 8.92 | 13.27 | 1.481× | +2.28 | 30/204 | 9/9 | +0.66 | +2.77 |
| Users by agent | 19.29 | 39.91 | 2.085× | -0.67 | 121/204 | 3/9 | -3.88 | +5.15 |
| Users by OS | 19.47 | 42.10 | 2.156× | -1.58 | 127/204 | 2/9 | -4.32 | +0.78 |
| Distinct campaigns | 2.02 | 7.85 | 3.640× | -1.90 | 191/204 | 0/9 | -2.36 | -1.50 |
| Users by language | 20.97 | 47.32 | 2.256× | -2.69 | 142/204 | 0/9 | -6.27 | -0.10 |
| Distinct client addresses | 10.88 | 31.15 | 2.913× | -4.70 | 183/204 | 0/9 | -6.66 | -3.94 |
| Original URL starts with https:// | 5.99 | 28.04 | 4.808× | -8.03 | 197/204 | 0/9 | -9.68 | -7.21 |
| Top titles by users | 138.94 | 294.28 | 2.115× | -8.20 | 125/204 | 1/9 | -20.29 | +3.71 |
| Referer contains www. | 32.70 | 103.22 | 3.178× | -18.90 | 187/204 | 0/9 | -24.83 | -14.91 |

