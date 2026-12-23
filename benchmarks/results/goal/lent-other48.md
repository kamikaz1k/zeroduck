# direct-lend · 14 queries across 2 complete comparisons

Each row compares the same two readers and DuckDB 2.0.1 on the same set of queries. All matched v47 results below are from those comparisons alone. Each direction contains an equal number of every engine order. The pooled row gives equal weight to each measured pass. A positive gap means time still to save, using sums of independent query medians.

| Runs | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut at median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | v47 | 1.923× | 1.631× | 663.59 | 1,082.42 | +122.38 | 1.718× | 10/48 | 14.1% |
| Pooled | direct-lend | 1.969× | 1.747× | 619.53 | 1,082.42 | +78.32 | 1.754× | 12/48 | 12.3% |
| [alternate-lend48 A](alternate-lend48.md) | v47 | 1.891× | 1.639× | 586.35 | 961.15 | +105.77 | 1.686× | 0/12 | 15.7% |
| [alternate-lend48 A](alternate-lend48.md) | direct-lend | 1.926× | 1.645× | 584.20 | 961.15 | +103.62 | 1.573× | 1/12 | 21.4% |
| [alternate-lend48 B](alternate-lend48.md) | v47 | 1.927× | 1.624× | 615.83 | 1,000.23 | +115.72 | 1.682× | 0/12 | 15.9% |
| [alternate-lend48 B](alternate-lend48.md) | direct-lend | 1.986× | 1.831× | 546.20 | 1,000.23 | +46.08 | 1.844× | 3/12 | 7.8% |
| [alternate-lent48 A](alternate-lent48.md) | v47 | 2.014× | 1.856× | 770.29 | 1,430.02 | +55.28 | 2.078× | 7/12 | 0.0% |
| [alternate-lent48 A](alternate-lent48.md) | direct-lend | 1.946× | 1.752× | 816.30 | 1,430.02 | +101.29 | 1.907× | 4/12 | 4.7% |
| [alternate-lent48 B](alternate-lent48.md) | v47 | 1.963× | 1.741× | 671.58 | 1,169.26 | +86.95 | 1.703× | 3/12 | 14.9% |
| [alternate-lent48 B](alternate-lent48.md) | direct-lend | 2.013× | 1.790× | 653.23 | 1,169.26 | +68.60 | 1.779× | 4/12 | 11.0% |

## Sensitivity to a six-pass rotation

Omit each of the 8 full six-order rotations once. Below are the smallest and largest remaining scores. This checks whether a single rotation determines the conclusion. The range is not a confidence interval. Every measured pass is retained above.

| Reader | Summed | Median pass |
|---|---:|---:|
| v47 | 1.622–1.648× | 1.682–1.756× |
| direct-lend | 1.699–1.778× | 1.727–1.826× |

## Paired speedup over v47

Each win counts a faster measured time in the same round. Direction wins use the median ratio per study and direction. Saved time is a median of paired differences. Positive residuals in the last column are above half the DuckDB median. The per-query residuals add to the pooled summed gap before rounding.

| Query | Directions won | Speedup range | Median | Saved ms | Wins | vs DuckDB | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| All queries | 3/4 | 0.935–1.154× | 1.022× | +11.12 | 25/48 | 1.754× | +78.32 |
| Original URL and search engine | 1/4 | 0.976–1.163× | 1.026× | +2.19 | 24/48 | 0.959× | +59.42 |
| Distinct original URLs | 3/4 | 0.827–1.425× | 1.106× | +8.52 | 29/48 | 1.300× | +34.02 |
| Distinct titles | 2/4 | 0.902–1.315× | 1.032× | +2.87 | 26/48 | 1.553× | +18.13 |
| Minor version and OS | 2/4 | 0.837–1.046× | 0.998× | -0.04 | 24/48 | 0.939× | +14.59 |
| Country and OS | 1/4 | 0.942–1.172× | 0.999× | -0.01 | 24/48 | 1.187× | +8.44 |
| Users by campaign source | 2/4 | 0.925–1.028× | 0.995× | -0.04 | 24/48 | 1.385× | +2.53 |
| Users by agent | 1/4 | 0.907–1.093× | 0.989× | -0.21 | 23/48 | 2.099× | -0.07 |
| Users by OS | 3/4 | 0.972–1.037× | 1.027× | +0.56 | 25/48 | 2.135× | -1.12 |
| Distinct campaigns | 0/4 | 0.920–0.985× | 0.955× | -0.09 | 19/48 | 3.690× | -2.08 |
| Users by language | 3/4 | 0.946–1.131× | 1.067× | +1.29 | 28/48 | 2.449× | -3.92 |
| Distinct client addresses | 3/4 | 0.898–1.151× | 0.959× | -0.42 | 23/48 | 3.089× | -6.31 |
| Original URL starts with https:// | 3/4 | 0.876–1.091× | 1.004× | +0.02 | 25/48 | 4.642× | -8.54 |
| Top titles by users | 2/4 | 0.968–1.022× | 0.998× | -0.31 | 24/48 | 2.262× | -14.21 |
| Referer contains www. | 2/4 | 0.952–1.003× | 0.973× | -0.86 | 21/48 | 3.348× | -22.56 |

[Audit and calculation](../../vm/repeated_lists.py)
