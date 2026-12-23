# direct-lend · 18 queries across 2 complete comparisons

Each row compares the same two readers and DuckDB 2.0.1 on the same set of queries. All matched v47 results below are from those comparisons alone. Each direction contains an equal number of every engine order. The pooled row gives equal weight to each measured pass. A positive gap means time still to save, using sums of independent query medians.

| Runs | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut at median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | v47 | 2.862× | 2.137× | 4,870.70 | 10,407.03 | -332.81 | 2.114× | 27/48 | 0.0% |
| Pooled | direct-lend | 2.742× | 2.245× | 4,635.32 | 10,407.03 | -568.19 | 2.398× | 31/48 | 0.0% |
| [main-lend48 A](main-lend48.md) | v47 | 2.848× | 1.878× | 4,618.04 | 8,673.68 | +281.20 | 1.753× | 5/12 | 12.4% |
| [main-lend48 A](main-lend48.md) | direct-lend | 2.507× | 2.066× | 4,197.54 | 8,673.68 | -139.30 | 2.165× | 6/12 | 0.0% |
| [main-lend48 B](main-lend48.md) | v47 | 2.946× | 2.079× | 4,013.99 | 8,343.53 | -157.78 | 2.054× | 8/12 | 0.0% |
| [main-lend48 B](main-lend48.md) | direct-lend | 2.922× | 2.296× | 3,633.25 | 8,343.53 | -538.52 | 2.210× | 8/12 | 0.0% |
| [main-lent48 A](main-lent48.md) | v47 | 2.288× | 2.008× | 6,340.69 | 12,730.04 | -24.33 | 2.109× | 6/12 | 0.0% |
| [main-lent48 A](main-lent48.md) | direct-lend | 2.438× | 1.992× | 6,391.23 | 12,730.04 | +26.21 | 2.342× | 7/12 | 0.0% |
| [main-lent48 B](main-lent48.md) | v47 | 3.310× | 2.898× | 5,199.69 | 15,067.91 | -2334.27 | 3.080× | 8/12 | 0.0% |
| [main-lent48 B](main-lent48.md) | direct-lend | 3.319× | 2.795× | 5,391.43 | 15,067.91 | -2142.52 | 3.167× | 10/12 | 0.0% |

## Sensitivity to a six-pass rotation

Omit each of the 8 full six-order rotations once. Below are the smallest and largest remaining scores. This checks whether a single rotation determines the conclusion. The range is not a confidence interval. Every measured pass is retained above.

| Reader | Summed | Median pass |
|---|---:|---:|
| v47 | 1.980–2.287× | 2.040–2.249× |
| direct-lend | 2.098–2.371× | 2.210–2.608× |

## Paired speedup over v47

Each win counts a faster measured time in the same round. Direction wins use the median ratio per study and direction. Saved time is a median of paired differences. Positive residuals in the last column are above half the DuckDB median. The per-query residuals add to the pooled summed gap before rounding.

| Query | Directions won | Speedup range | Median | Saved ms | Wins | vs DuckDB | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| All queries | 3/4 | 0.921–1.294× | 1.068× | +349.60 | 25/48 | 2.398× | -568.19 |
| Q15 engine and phrase ranking | 1/4 | 0.790–1.149× | 0.983× | -7.81 | 22/48 | 1.467× | +166.39 |
| Q13 phrase ranking | 3/4 | 0.802–1.318× | 0.998× | -5.56 | 24/48 | 1.683× | +46.91 |
| Q6 distinct phrases | 2/4 | 0.651–1.127× | 1.045× | +14.32 | 27/48 | 1.643× | +32.50 |
| SF10 lineitem | 2/4 | 0.938–1.440× | 1.067× | +8.53 | 26/48 | 2.301× | +12.51 |
| Title nonempty | 3/4 | 0.768–1.269× | 0.945× | -12.11 | 22/48 | 2.105× | +6.49 |
| Hits regions | 2/4 | 0.924–1.200× | 1.021× | +0.17 | 25/48 | 2.221× | -0.32 |
| Model nonempty | 2/4 | 0.895–1.224× | 1.048× | +0.08 | 25/48 | 4.201× | -2.03 |
| Q37 URL ranking | 1/4 | 0.798–1.088× | 1.015× | +0.41 | 24/48 | 2.277× | -8.02 |
| NYC taxi | 2/4 | 0.805–1.529× | 1.147× | +6.41 | 28/48 | 2.716× | -9.42 |
| Q38 Title ranking | 2/4 | 0.811–1.063× | 1.005× | +0.08 | 24/48 | 3.110× | -10.46 |
| URL nonempty | 3/4 | 0.980–1.247× | 1.136× | +4.94 | 26/48 | 3.328× | -18.35 |
| Q2 count | 1/4 | 0.796–1.331× | 1.002× | -0.00 | 24/48 | 7.866× | -24.19 |
| Q11 distinct users by model | 2/4 | 0.851–1.227× | 0.991× | -1.72 | 23/48 | 2.304× | -28.01 |
| Q8 grouped count | 2/4 | 0.877–1.329× | 1.096× | +0.46 | 28/48 | 11.762× | -28.29 |
| Q9 distinct users by region | 4/4 | 1.020–1.781× | 1.172× | +43.58 | 29/48 | 1.978× | -50.11 |
| Q5 distinct users | 3/4 | 0.822–1.212× | 0.999× | -4.20 | 24/48 | 2.742× | -88.43 |
| Q14 distinct users by phrase | 3/4 | 0.711–1.458× | 1.165× | +76.70 | 26/48 | 2.237× | -169.80 |
| Q21 URL contains | 2/4 | 0.985–1.331× | 1.053× | +64.40 | 27/48 | 2.537× | -395.54 |

[Audit and calculation](../../vm/repeated_lists.py)
