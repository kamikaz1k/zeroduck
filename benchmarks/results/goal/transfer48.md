# direct-index-next · 14 queries across 2 complete comparisons

Each row compares the same two readers and DuckDB 2.0.1 on the same set of queries. All matched v47 results below are from those comparisons alone. Each direction contains an equal number of every engine order. The pooled row gives equal weight to each measured pass. A positive gap means time still to save, using sums of independent query medians.

| Runs | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut at median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | v47 | 1.983× | 1.677× | 580.96 | 974.12 | +93.90 | 1.774× | 13/48 | 11.3% |
| Pooled | direct-index-next | 2.026× | 1.786× | 545.35 | 974.12 | +58.29 | 1.735× | 11/48 | 13.3% |
| [alternate-prefetch-list48 A](alternate-prefetch-list48.md) | v47 | 1.953× | 1.641× | 580.79 | 953.31 | +104.13 | 1.723× | 4/12 | 13.9% |
| [alternate-prefetch-list48 A](alternate-prefetch-list48.md) | direct-index-next | 1.930× | 1.645× | 579.49 | 953.31 | +102.83 | 1.498× | 1/12 | 25.1% |
| [alternate-prefetch-list48 B](alternate-prefetch-list48.md) | v47 | 2.058× | 1.774× | 560.87 | 995.13 | +63.31 | 1.861× | 3/12 | 7.0% |
| [alternate-prefetch-list48 B](alternate-prefetch-list48.md) | direct-index-next | 2.055× | 1.814× | 548.51 | 995.13 | +50.94 | 1.760× | 2/12 | 12.0% |
| [alternate-again48 A](alternate-again48.md) | v47 | 1.919× | 1.598× | 619.27 | 989.51 | +124.52 | 1.580× | 2/12 | 21.0% |
| [alternate-again48 A](alternate-again48.md) | direct-index-next | 2.061× | 1.757× | 563.10 | 989.51 | +68.34 | 1.776× | 3/12 | 11.2% |
| [alternate-again48 B](alternate-again48.md) | v47 | 2.061× | 1.724× | 580.84 | 1,001.13 | +80.28 | 1.786× | 4/12 | 10.7% |
| [alternate-again48 B](alternate-again48.md) | direct-index-next | 2.156× | 1.864× | 537.09 | 1,001.13 | +36.53 | 1.873× | 5/12 | 6.4% |

## Sensitivity to a six-pass rotation

Omit each of the 8 full six-order rotations once. Below are the smallest and largest remaining scores. This checks whether a single rotation determines the conclusion. The range is not a confidence interval. Every measured pass is retained above.

| Reader | Summed | Median pass |
|---|---:|---:|
| v47 | 1.639–1.710× | 1.723–1.800× |
| direct-index-next | 1.767–1.809× | 1.709–1.797× |

## Paired speedup over v47

Each win counts a faster measured time in the same round. Direction wins use the median ratio per study and direction. Saved time is a median of paired differences. Positive residuals in the last column are above half the DuckDB median. The per-query residuals add to the pooled summed gap before rounding.

| Query | Directions won | Speedup range | Median | Saved ms | Wins | vs DuckDB | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| All queries | 2/4 | 0.940–1.076× | 1.029× | +16.07 | 27/48 | 1.735× | +58.29 |
| Original URL and search engine | 3/4 | 0.969–1.164× | 1.064× | +5.58 | 29/48 | 1.087× | +48.44 |
| Distinct original URLs | 4/4 | 1.007–1.125× | 1.015× | +1.05 | 29/48 | 1.216× | +27.24 |
| Distinct titles | 0/4 | 0.862–0.987× | 0.968× | -2.77 | 15/48 | 1.458× | +20.61 |
| Minor version and OS | 3/4 | 0.952–1.131× | 1.051× | +1.38 | 31/48 | 1.084× | +12.23 |
| Country and OS | 3/4 | 0.966–1.261× | 1.111× | +1.89 | 29/48 | 1.265× | +7.49 |
| Users by campaign source | 3/4 | 0.971–1.145× | 1.026× | +0.20 | 28/48 | 1.666× | +1.06 |
| Distinct campaigns | 2/4 | 0.953–1.090× | 0.999× | -0.00 | 24/48 | 3.519× | -1.64 |
| Users by agent | 2/4 | 0.993–1.027× | 1.006× | +0.10 | 25/48 | 2.275× | -2.51 |
| Users by OS | 3/4 | 0.960–1.213× | 1.011× | +0.18 | 27/48 | 2.378× | -4.30 |
| Distinct client addresses | 4/4 | 1.005–1.091× | 1.045× | +0.43 | 30/48 | 2.857× | -4.73 |
| Users by language | 4/4 | 1.009–1.119× | 1.065× | +1.21 | 34/48 | 2.547× | -5.54 |
| Original URL starts with https:// | 1/4 | 0.939–1.082× | 0.991× | -0.05 | 19/48 | 4.735× | -8.20 |
| Top titles by users | 3/4 | 0.963–1.072× | 1.040× | +5.17 | 28/48 | 2.210× | -14.10 |
| Referer contains www. | 3/4 | 0.928–1.045× | 1.003× | +0.08 | 27/48 | 3.077× | -17.75 |

[Audit and calculation](../../vm/repeated_lists.py)
