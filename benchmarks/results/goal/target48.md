# direct-index-next · 18 queries across 2 complete comparisons

Each row compares the same two readers and DuckDB 2.0.1 on the same set of queries. All matched v47 results below are from those comparisons alone. Each direction contains an equal number of every engine order. The pooled row gives equal weight to each measured pass. A positive gap means time still to save, using sums of independent query medians.

| Runs | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut at median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | v47 | 2.601× | 1.996× | 4,332.47 | 8,646.07 | +9.44 | 1.971× | 22/48 | 1.5% |
| Pooled | direct-index-next | 2.710× | 2.300× | 3,758.43 | 8,646.07 | -564.61 | 2.349× | 32/48 | 0.0% |
| [prefetchlists48 A](prefetchlists48.md) | v47 | 2.460× | 2.047× | 4,174.38 | 8,544.21 | -97.72 | 2.056× | 7/12 | 0.0% |
| [prefetchlists48 A](prefetchlists48.md) | direct-index-next | 2.471× | 2.162× | 3,951.20 | 8,544.21 | -320.90 | 2.388× | 9/12 | 0.0% |
| [prefetchlists48 B](prefetchlists48.md) | v47 | 2.694× | 1.728× | 4,757.54 | 8,220.06 | +647.51 | 1.613× | 3/12 | 19.4% |
| [prefetchlists48 B](prefetchlists48.md) | direct-index-next | 3.179× | 2.451× | 3,354.01 | 8,220.06 | -756.02 | 2.548× | 8/12 | 0.0% |
| [prefetchagain48 A](prefetchagain48.md) | v47 | 2.329× | 1.931× | 4,573.12 | 8,830.63 | +157.81 | 2.055× | 7/12 | 0.0% |
| [prefetchagain48 A](prefetchagain48.md) | direct-index-next | 2.420× | 2.174× | 4,062.13 | 8,830.63 | -353.18 | 2.006× | 6/12 | 0.0% |
| [prefetchagain48 B](prefetchagain48.md) | v47 | 2.945× | 2.387× | 4,610.80 | 11,005.67 | -892.04 | 1.985× | 5/12 | 0.7% |
| [prefetchagain48 B](prefetchagain48.md) | direct-index-next | 2.974× | 2.591× | 4,248.33 | 11,005.67 | -1254.51 | 2.351× | 9/12 | 0.0% |

## Sensitivity to a six-pass rotation

Omit each of the 8 full six-order rotations once. Below are the smallest and largest remaining scores. This checks whether a single rotation determines the conclusion. The range is not a confidence interval. Every measured pass is retained above.

| Reader | Summed | Median pass |
|---|---:|---:|
| v47 | 1.958–2.034× | 1.946–1.999× |
| direct-index-next | 2.239–2.381× | 2.258–2.391× |

## Paired speedup over v47

Each win counts a faster measured time in the same round. Direction wins use the median ratio per study and direction. Saved time is a median of paired differences. Positive residuals in the last column are above half the DuckDB median. The per-query residuals add to the pooled summed gap before rounding.

| Query | Directions won | Speedup range | Median | Saved ms | Wins | vs DuckDB | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| All queries | 4/4 | 1.061–1.581× | 1.176× | +740.53 | 35/48 | 2.349× | -564.61 |
| Q6 distinct phrases | 2/4 | 0.865–1.162× | 0.994× | -2.56 | 22/48 | 1.562× | +71.22 |
| Q13 phrase ranking | 3/4 | 0.906–1.553× | 1.141× | +44.15 | 32/48 | 1.901× | +25.01 |
| Title nonempty | 2/4 | 0.896–1.267× | 1.119× | +9.50 | 25/48 | 1.744× | +20.73 |
| Q9 distinct users by region | 3/4 | 0.966–1.469× | 1.399× | +113.80 | 33/48 | 1.910× | +10.36 |
| Hits regions | 3/4 | 0.873–1.173× | 1.060× | +0.50 | 27/48 | 1.950× | +0.93 |
| SF10 lineitem | 3/4 | 0.924–1.255× | 1.156× | +8.98 | 27/48 | 1.981× | -1.40 |
| Model nonempty | 3/4 | 0.916–1.249× | 1.097× | +0.17 | 27/48 | 3.856× | -1.81 |
| NYC taxi | 2/4 | 0.939–1.105× | 1.056× | +2.46 | 26/48 | 2.157× | -3.35 |
| Q38 Title ranking | 3/4 | 0.991–1.141× | 1.054× | +0.91 | 27/48 | 2.830× | -7.18 |
| Q37 URL ranking | 4/4 | 1.084–1.221× | 1.129× | +4.19 | 30/48 | 2.263× | -8.88 |
| Q15 engine and phrase ranking | 3/4 | 0.923–1.648× | 1.059× | +26.47 | 25/48 | 1.825× | -20.17 |
| Q2 count | 2/4 | 0.898–1.097× | 0.965× | -0.18 | 23/48 | 8.679× | -22.61 |
| Q8 grouped count | 2/4 | 0.837–1.289× | 1.055× | +0.20 | 26/48 | 12.599× | -26.05 |
| Q11 distinct users by model | 3/4 | 0.969–1.624× | 1.174× | +12.62 | 30/48 | 2.389× | -28.17 |
| URL nonempty | 2/4 | 0.772–1.168× | 1.055× | +1.39 | 25/48 | 3.215× | -33.96 |
| Q5 distinct users | 3/4 | 0.677–1.250× | 1.061× | +10.29 | 26/48 | 2.665× | -59.09 |
| Q21 URL contains | 4/4 | 1.008–1.492× | 1.233× | +217.04 | 32/48 | 2.562× | -150.41 |
| Q14 distinct users by phrase | 3/4 | 0.908–1.883× | 1.304× | +130.73 | 33/48 | 2.926× | -329.76 |

[Audit and calculation](../../vm/repeated_lists.py)
