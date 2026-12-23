## Recent-pair cache and partition capacity

Means over 3 untimed calls per input. Every output matched DuckDB. The producer submits a selected pair only after checking for identical adjacent pairs. Hits and bypasses use all submissions as the denominator. The active hit rate excludes bypasses. The final column counts requests charged to the suspension policy, including unsuccessful requests for an already full log.

Each successful reservation adds 4 KiB, including unused capacity. The sum of all 64 lengths must agree exactly with the count of reservations. Fallback is a trip to the shared set after a full partition. It excludes reducer replay.

| Input | Reader | Submitted | Hits | Bypass | Active hit rate | Logged | Fallback | Reserved MiB | Full of 64 | Charges |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | observe-cache | 515,401 | 0.00% | 89.72% | 0.00% | 515,401 | 0 | 8.7 | 0.0 | 2,229 |
| pairs-runs | observe-page | 515,401 | 0.00% | 70.33% | 0.00% | 515,401 | 0 | 8.8 | 0.0 | 2,245 |
| pairs-runs | observe-probe | 515,401 | 0.00% | 74.55% | 0.00% | 515,401 | 0 | 8.7 | 0.0 | 1,722 |
| pairs-shuffled | observe-cache | 4,123,148 | 1.74% | 67.89% | 5.43% | 4,051,244 | 0 | 62.8 | 0.0 | 16,079 |
| pairs-shuffled | observe-page | 4,123,148 | 1.78% | 67.22% | 5.44% | 4,049,681 | 0 | 62.8 | 0.0 | 16,076 |
| pairs-shuffled | observe-probe | 4,123,148 | 0.35% | 92.73% | 4.79% | 4,108,799 | 0 | 63.7 | 0.0 | 15,789 |
| pairs-taxi | observe-cache | 41,021,641 | 69.47% | 5.56% | 73.56% | 12,523,426 | 0 | 192.1 | 0.0 | 49,181 |
| pairs-taxi | observe-page | 41,021,641 | 70.14% | 5.47% | 74.20% | 12,250,428 | 0 | 187.9 | 0.0 | 48,098 |
| pairs-taxi | observe-probe | 41,021,641 | 67.81% | 11.00% | 76.19% | 13,203,516 | 0 | 202.5 | 0.0 | 51,321 |
| pairs-regions | observe-cache | 1,326,287 | 79.12% | 3.22% | 81.76% | 276,891 | 0 | 5.2 | 0.0 | 1,335 |
| pairs-regions | observe-page | 1,326,287 | 81.82% | 0.00% | 81.82% | 241,122 | 0 | 4.7 | 0.0 | 1,193 |
| pairs-regions | observe-probe | 1,326,287 | 81.32% | 0.00% | 81.32% | 247,764 | 0 | 4.8 | 0.0 | 728 |
| pairs-engine | observe-cache | 2,215,911 | 17.46% | 17.88% | 21.25% | 1,829,039 | 0 | 28.9 | 0.0 | 7,404 |
| pairs-engine | observe-page | 2,215,911 | 18.33% | 16.33% | 21.91% | 1,809,760 | 0 | 28.6 | 0.0 | 7,328 |
| pairs-engine | observe-probe | 2,215,911 | 10.73% | 63.57% | 29.46% | 1,978,040 | 0 | 31.2 | 0.0 | 7,483 |
| pairs-counter | observe-cache | 1,338,764 | 0.02% | 79.34% | 0.08% | 1,338,549 | 0 | 21.5 | 0.0 | 5,496 |
| pairs-counter | observe-page | 1,338,764 | 0.02% | 74.61% | 0.07% | 1,338,541 | 0 | 21.4 | 0.0 | 5,490 |
| pairs-counter | observe-probe | 1,338,764 | 0.00% | 89.78% | 0.00% | 1,338,762 | 0 | 21.4 | 0.0 | 4,964 |
| pairs-refresh | observe-cache | 3,719,781 | 53.83% | 20.58% | 67.78% | 1,717,285 | 0 | 27.2 | 0.0 | 6,951 |
| pairs-refresh | observe-page | 3,719,781 | 54.03% | 19.62% | 67.21% | 1,710,162 | 0 | 27.0 | 0.0 | 6,907 |
| pairs-refresh | observe-probe | 3,719,781 | 50.44% | 30.63% | 72.71% | 1,843,670 | 0 | 29.1 | 0.0 | 6,937 |
| report-Q9-8 | observe-cache | 1,345,711 | 0.04% | 74.06% | 0.14% | 1,345,214 | 0 | 21.5 | 0.0 | 5,507 |
| report-Q9-8 | observe-page | 1,345,711 | 0.04% | 71.22% | 0.14% | 1,345,182 | 0 | 21.5 | 0.0 | 5,500 |
| report-Q9-8 | observe-probe | 1,345,711 | 0.01% | 89.79% | 0.11% | 1,345,566 | 0 | 21.5 | 0.0 | 4,988 |
| report-Q9-100 | observe-cache | 22,125,992 | 0.16% | 78.60% | 0.73% | 22,091,195 | 0 | 338.1 | 0.0 | 86,544 |
| report-Q9-100 | observe-page | 22,125,992 | 0.13% | 78.53% | 0.62% | 22,096,395 | 0 | 338.2 | 0.0 | 86,569 |
| report-Q9-100 | observe-probe | 22,125,992 | 0.02% | 96.31% | 0.59% | 22,121,149 | 0 | 338.5 | 0.0 | 86,156 |
| report-Q11-100 | observe-cache | 1,429,407 | 0.21% | 83.69% | 1.26% | 1,426,462 | 0 | 22.7 | 0.0 | 5,819 |
| report-Q11-100 | observe-page | 1,429,407 | 0.53% | 71.73% | 1.89% | 1,421,788 | 0 | 22.7 | 0.0 | 5,799 |
| report-Q11-100 | observe-probe | 1,429,407 | 0.16% | 90.60% | 1.65% | 1,427,183 | 0 | 22.8 | 0.0 | 5,315 |
| report-Q14-100 | observe-cache | 10,947,996 | 0.15% | 78.58% | 0.68% | 10,932,018 | 0 | 167.8 | 0.0 | 42,964 |
| report-Q14-100 | observe-page | 10,947,996 | 0.15% | 77.80% | 0.66% | 10,931,864 | 0 | 167.8 | 0.0 | 42,957 |
| report-Q14-100 | observe-probe | 10,947,996 | 0.02% | 95.84% | 0.59% | 10,945,319 | 0 | 168.0 | 0.0 | 42,496 |
| pairs-quantity | observe-cache | 59,986,000 | 0.07% | 79.51% | 0.33% | 33,554,432 | 26,390,966 | 512.0 | 64.0 | 26,522,038 |
| pairs-quantity | observe-page | 59,986,000 | 0.07% | 79.48% | 0.33% | 33,554,432 | 26,390,995 | 512.0 | 64.0 | 26,522,067 |
| pairs-quantity | observe-probe | 59,986,000 | 0.01% | 96.74% | 0.33% | 33,554,432 | 26,425,212 | 512.0 | 64.0 | 26,555,772 |

[All worker events](cycle48-counts.csv) · [Checksums](cycle48-counts.err) · [Hook audit](../../../tests/check_observed_pairs.py)
