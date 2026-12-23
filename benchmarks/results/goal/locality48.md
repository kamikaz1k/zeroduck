# Repeating a query and running the whole list

Compare the installed v47 and DuckDB on the same 18 queries, with the same result checks and eight guest CPUs. The first study repeats one case at a time for 40 rounds, with five engines in rotation. The others run each case once in a complete pass before changing engines. The latter contribute 96 rounds with three engines in rotation. Only one v47 and one DuckDB observation from each round enter the totals. Warmups are excluded.

The comparisons ran at different times. Engine rotation, intervening data, guest cache contents and host activity can all change the result. A disk read is a positive guest read delta during a call. A zero does not establish cache residency on the host. CPU includes other work in the guest. All calls are retained.

| Study | Rounds | v47 ms | DuckDB ms | Summed | Gap ms | v47 reads | DuckDB reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| [quiet48](quiet48-summary.md) | 40 | 2,283.08 | 4,966.68 | 2.175× | -200.26 | 7/720 | 30/720 |
| [controllists47](controllists47.md) | 24 | 4,106.29 | 7,973.10 | 1.942× | +119.74 | 345/432 | 357/432 |
| [directlists48](directlists48.md) | 24 | 4,368.38 | 8,233.73 | 1.885× | +251.52 | 347/432 | 350/432 |
| [prefetchlists48](prefetchlists48.md) | 24 | 4,330.71 | 8,243.39 | 1.903× | +209.01 | 339/432 | 353/432 |
| [freshlists47](freshlists47.md) | 24 | 4,385.76 | 8,835.21 | 2.015× | -31.84 | 350/432 | 367/432 |
| All complete lists | 96 | 4,280.75 | 8,151.43 | 1.904× | +205.04 | 1381/1728 | 1427/1728 |

## Change in the time needed to reach 2×

Gap is the median v47 time minus half the median DuckDB time. A positive change means the target is harder in full lists. Changes add up to the difference between the pooled full-list gap and the repeated query gap, before rounding.

| Query | Repeat v47 | List v47 | Repeat DuckDB | List DuckDB | Repeat gap | List gap | Change ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 371.16 | 1,215.35 | 1,290.59 | 2,481.30 | -274.13 | -25.30 | +248.83 |
| Q9 distinct users by region | 233.01 | 425.80 | 446.10 | 600.30 | +9.96 | +125.64 | +115.68 |
| Q13 phrase ranking | 264.90 | 439.43 | 441.55 | 657.44 | +44.13 | +110.71 | +66.58 |
| SF10 lineitem | 43.97 | 138.36 | 116.45 | 249.99 | -14.26 | +13.37 | +27.63 |
| Title nonempty | 37.79 | 96.84 | 86.93 | 154.02 | -5.67 | +19.84 | +25.51 |
| Q6 distinct phrases | 268.28 | 350.93 | 410.88 | 537.56 | +62.84 | +82.15 | +19.31 |
| Q11 distinct users by model | 52.32 | 86.76 | 124.65 | 175.47 | -10.00 | -0.98 | +9.03 |
| Q5 distinct users | 106.42 | 181.83 | 322.16 | 462.31 | -54.67 | -49.33 | +5.34 |
| URL nonempty | 10.33 | 46.03 | 51.17 | 119.66 | -15.25 | -13.80 | +1.45 |
| Hits regions | 5.76 | 9.38 | 11.19 | 17.82 | +0.17 | +0.47 | +0.31 |
| Model nonempty | 1.01 | 2.03 | 4.69 | 6.55 | -1.33 | -1.25 | +0.08 |
| NYC taxi | 10.75 | 46.02 | 29.99 | 100.54 | -4.24 | -4.25 | -0.00 |
| Q37 URL ranking | 27.02 | 37.59 | 59.15 | 83.55 | -2.56 | -4.19 | -1.63 |
| Q38 Title ranking | 13.20 | 16.75 | 35.59 | 47.40 | -4.60 | -6.95 | -2.35 |
| Q14 distinct users by phrase | 452.18 | 663.99 | 909.74 | 1,350.73 | -2.69 | -11.38 | -8.69 |
| Q2 count | 3.55 | 6.66 | 26.55 | 51.92 | -9.72 | -19.30 | -9.58 |
| Q8 grouped count | 3.18 | 4.50 | 28.40 | 56.92 | -11.02 | -23.96 | -12.94 |
| Q15 engine and phrase ranking | 378.25 | 512.51 | 570.92 | 997.96 | +92.78 | +13.53 | -79.25 |

## v47 guest activity

Medians of each counter separately. Effective cores divide guest CPU time by wall time for each call before taking the median.

| Query | Repeat reads | List reads | Repeat MiB | List MiB | Repeat CPU ms | List CPU ms | Repeat cores | List cores |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 0/40 | 96/96 | 0.00 | 1028.56 | 2908.2 | 6510.0 | 7.82 | 5.96 |
| Q14 distinct users by phrase | 5/40 | 72/96 | 0.00 | 1.30 | 3289.9 | 4701.4 | 7.26 | 7.20 |
| Q9 distinct users by region | 1/40 | 95/96 | 0.00 | 44.17 | 1551.0 | 2643.3 | 6.75 | 6.39 |
| Q13 phrase ranking | 1/40 | 62/96 | 0.00 | 0.08 | 1927.9 | 2990.4 | 7.28 | 7.29 |
| Q15 engine and phrase ranking | 0/40 | 95/96 | 0.00 | 11.06 | 2770.5 | 3593.8 | 7.35 | 7.04 |
| SF10 lineitem | 0/40 | 87/96 | 0.00 | 161.78 | 341.2 | 619.4 | 7.85 | 4.76 |
| Q6 distinct phrases | 0/40 | 68/96 | 0.00 | 0.06 | 1954.4 | 2546.0 | 7.35 | 7.30 |
| Q5 distinct users | 0/40 | 61/96 | 0.00 | 0.15 | 732.8 | 1136.0 | 6.93 | 6.98 |
| Title nonempty | 0/40 | 89/96 | 0.00 | 141.67 | 210.7 | 421.7 | 5.56 | 5.06 |
| URL nonempty | 0/40 | 91/96 | 0.00 | 78.73 | 38.9 | 103.0 | 3.72 | 3.05 |
| NYC taxi | 0/40 | 86/96 | 0.00 | 43.10 | 78.0 | 137.6 | 7.57 | 3.38 |
| Q11 distinct users by model | 0/40 | 94/96 | 0.00 | 4.65 | 373.0 | 507.3 | 7.15 | 6.11 |
| Q37 URL ranking | 0/40 | 58/96 | 0.00 | 0.36 | 124.2 | 183.7 | 4.63 | 4.89 |
| Hits regions | 0/40 | 78/96 | 0.00 | 2.06 | 34.1 | 37.6 | 6.77 | 4.91 |
| Q38 Title ranking | 0/40 | 85/96 | 0.00 | 9.21 | 58.6 | 72.9 | 4.53 | 4.51 |
| Q2 count | 0/40 | 51/96 | 0.00 | 0.00 | 23.1 | 31.2 | 6.75 | 5.90 |
| Q8 grouped count | 0/40 | 30/96 | 0.00 | 0.00 | 20.1 | 26.9 | 6.45 | 6.30 |
| Model nonempty | 0/40 | 83/96 | 0.00 | 0.15 | 4.4 | 5.9 | 4.24 | 2.99 |

## DuckDB guest activity

Medians of each counter separately. Effective cores divide guest CPU time by wall time for each call before taking the median.

| Query | Repeat reads | List reads | Repeat MiB | List MiB | Repeat CPU ms | List CPU ms | Repeat cores | List cores |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 1/40 | 96/96 | 0.00 | 2291.56 | 10059.0 | 18547.8 | 7.82 | 7.67 |
| Q14 distinct users by phrase | 28/40 | 96/96 | 1.76 | 112.44 | 7067.5 | 10437.8 | 7.74 | 7.73 |
| Q15 engine and phrase ranking | 0/40 | 96/96 | 0.00 | 32.48 | 4358.2 | 7425.1 | 7.67 | 7.57 |
| Q13 phrase ranking | 0/40 | 45/96 | 0.00 | 0.00 | 3400.3 | 4996.1 | 7.68 | 7.66 |
| Q9 distinct users by region | 0/40 | 94/96 | 0.00 | 46.92 | 3374.8 | 4601.2 | 7.72 | 7.65 |
| Q5 distinct users | 0/40 | 49/96 | 0.00 | 0.19 | 2477.3 | 3521.0 | 7.70 | 7.66 |
| SF10 lineitem | 0/40 | 96/96 | 0.00 | 210.16 | 901.9 | 1781.4 | 7.80 | 7.16 |
| Q6 distinct phrases | 0/40 | 38/96 | 0.00 | 0.00 | 3132.4 | 4032.7 | 7.66 | 7.65 |
| NYC taxi | 0/40 | 96/96 | 0.00 | 84.94 | 218.8 | 547.3 | 7.34 | 5.78 |
| URL nonempty | 0/40 | 96/96 | 0.00 | 111.42 | 329.1 | 679.9 | 6.54 | 6.22 |
| Title nonempty | 0/40 | 95/96 | 0.00 | 116.39 | 558.1 | 955.0 | 6.48 | 6.39 |
| Q11 distinct users by model | 1/40 | 96/96 | 0.00 | 18.98 | 928.6 | 1253.8 | 7.48 | 7.30 |
| Q8 grouped count | 0/40 | 58/96 | 0.00 | 1.71 | 179.5 | 334.7 | 6.37 | 5.76 |
| Q2 count | 0/40 | 47/96 | 0.00 | 0.00 | 167.4 | 293.9 | 6.40 | 5.98 |
| Q37 URL ranking | 0/40 | 78/96 | 0.00 | 17.65 | 227.5 | 341.3 | 4.12 | 4.09 |
| Q38 Title ranking | 0/40 | 94/96 | 0.00 | 17.82 | 143.2 | 201.2 | 4.11 | 4.29 |
| Hits regions | 0/40 | 96/96 | 0.00 | 5.65 | 64.2 | 91.1 | 5.90 | 5.47 |
| Model nonempty | 0/40 | 61/96 | 0.00 | 0.06 | 21.2 | 27.3 | 4.60 | 4.13 |

[Analysis](../../vm/query_locality.py) · [Per-query target gaps](distance48.md)
