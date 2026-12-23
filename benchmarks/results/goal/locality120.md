# Repeating a query and running the whole list

Compare the installed v47 and DuckDB on the same 18 queries, with the same result checks and eight guest CPUs. The first study repeats one case at a time for 40 rounds, with five engines in rotation. The others run each case once in a complete pass before changing engines. The latter contribute 120 rounds with three engines in rotation. Only one v47 and one DuckDB observation from each round enter the totals. Warmups are excluded.

The comparisons ran at different times. Engine rotation, intervening data, guest cache contents and host activity can all change the result. A disk read is a positive guest read delta during a call. A zero does not establish cache residency on the host. CPU includes other work in the guest. All calls are retained.

| Study | Rounds | v47 ms | DuckDB ms | Summed | Gap ms | v47 reads | DuckDB reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| [quiet48](quiet48-summary.md) | 40 | 2,283.08 | 4,966.68 | 2.175× | -200.26 | 7/720 | 30/720 |
| [controllists47](controllists47.md) | 24 | 4,106.29 | 7,973.10 | 1.942× | +119.74 | 345/432 | 357/432 |
| [directlists48](directlists48.md) | 24 | 4,368.38 | 8,233.73 | 1.885× | +251.52 | 347/432 | 350/432 |
| [prefetchlists48](prefetchlists48.md) | 24 | 4,330.71 | 8,243.39 | 1.903× | +209.01 | 339/432 | 353/432 |
| [freshlists47](freshlists47.md) | 24 | 4,385.76 | 8,835.21 | 2.015× | -31.84 | 350/432 | 367/432 |
| [prefetchagain48](prefetchagain48.md) | 24 | 4,477.17 | 9,110.02 | 2.035× | -77.83 | 324/432 | 355/432 |
| All complete lists | 120 | 4,298.56 | 8,273.14 | 1.925× | +161.99 | 1705/2160 | 1782/2160 |

## Change in the time needed to reach 2×

Gap is the median v47 time minus half the median DuckDB time. A positive change means the target is harder in full lists. Changes add up to the difference between the pooled full-list gap and the repeated query gap, before rounding.

| Query | Repeat v47 | List v47 | Repeat DuckDB | List DuckDB | Repeat gap | List gap | Change ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 371.16 | 1,215.35 | 1,290.59 | 2,488.05 | -274.13 | -28.68 | +245.45 |
| Q9 distinct users by region | 233.01 | 429.37 | 446.10 | 600.30 | +9.96 | +129.22 | +119.26 |
| Q13 phrase ranking | 264.90 | 425.79 | 441.55 | 671.42 | +44.13 | +90.08 | +45.95 |
| SF10 lineitem | 43.97 | 152.65 | 116.45 | 264.72 | -14.26 | +20.29 | +34.55 |
| Title nonempty | 37.79 | 96.84 | 86.93 | 167.89 | -5.67 | +12.90 | +18.57 |
| Q6 distinct phrases | 268.28 | 350.93 | 410.88 | 544.03 | +62.84 | +78.91 | +16.07 |
| Q11 distinct users by model | 52.32 | 88.57 | 124.65 | 178.22 | -10.00 | -0.54 | +9.47 |
| NYC taxi | 10.75 | 51.22 | 29.99 | 100.54 | -4.24 | +0.95 | +5.19 |
| Q5 distinct users | 106.42 | 181.83 | 322.16 | 464.84 | -54.67 | -50.59 | +4.07 |
| Hits regions | 5.76 | 9.51 | 11.19 | 17.66 | +0.17 | +0.68 | +0.52 |
| Model nonempty | 1.01 | 2.02 | 4.69 | 6.84 | -1.33 | -1.40 | -0.07 |
| URL nonempty | 10.33 | 47.31 | 51.17 | 128.65 | -15.25 | -17.01 | -1.76 |
| Q37 URL ranking | 27.02 | 37.98 | 59.15 | 85.48 | -2.56 | -4.76 | -2.20 |
| Q38 Title ranking | 13.20 | 17.19 | 35.59 | 49.39 | -4.60 | -7.51 | -2.91 |
| Q2 count | 3.55 | 6.83 | 26.55 | 53.40 | -9.72 | -19.87 | -10.15 |
| Q8 grouped count | 3.18 | 4.51 | 28.40 | 59.27 | -11.02 | -25.12 | -14.10 |
| Q14 distinct users by phrase | 452.18 | 667.68 | 909.74 | 1,388.31 | -2.69 | -26.47 | -23.78 |
| Q15 engine and phrase ranking | 378.25 | 512.98 | 570.92 | 1,004.12 | +92.78 | +10.92 | -81.86 |

## v47 guest activity

Medians of each counter separately. Effective cores divide guest CPU time by wall time for each call before taking the median.

| Query | Repeat reads | List reads | Repeat MiB | List MiB | Repeat CPU ms | List CPU ms | Repeat cores | List cores |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 0/40 | 120/120 | 0.00 | 1017.74 | 2908.2 | 6648.5 | 7.82 | 6.01 |
| Q14 distinct users by phrase | 5/40 | 91/120 | 0.00 | 2.16 | 3289.9 | 4795.9 | 7.26 | 7.20 |
| Q9 distinct users by region | 1/40 | 117/120 | 0.00 | 42.44 | 1551.0 | 2666.4 | 6.75 | 6.45 |
| Q13 phrase ranking | 1/40 | 74/120 | 0.00 | 0.04 | 1927.9 | 2884.8 | 7.28 | 7.29 |
| Q15 engine and phrase ranking | 0/40 | 118/120 | 0.00 | 10.94 | 2770.5 | 3630.6 | 7.35 | 7.05 |
| SF10 lineitem | 0/40 | 108/120 | 0.00 | 162.27 | 341.2 | 632.0 | 7.85 | 4.63 |
| Q6 distinct phrases | 0/40 | 80/120 | 0.00 | 0.05 | 1954.4 | 2544.2 | 7.35 | 7.30 |
| Q5 distinct users | 0/40 | 76/120 | 0.00 | 0.03 | 732.8 | 1136.2 | 6.93 | 6.98 |
| Title nonempty | 0/40 | 111/120 | 0.00 | 119.78 | 210.7 | 418.1 | 5.56 | 5.18 |
| NYC taxi | 0/40 | 107/120 | 0.00 | 38.27 | 78.0 | 138.9 | 7.57 | 3.27 |
| URL nonempty | 0/40 | 112/120 | 0.00 | 71.21 | 38.9 | 106.5 | 3.72 | 3.04 |
| Q11 distinct users by model | 0/40 | 118/120 | 0.00 | 5.12 | 373.0 | 508.5 | 7.15 | 6.07 |
| Q37 URL ranking | 0/40 | 75/120 | 0.00 | 0.38 | 124.2 | 188.6 | 4.63 | 4.93 |
| Q38 Title ranking | 0/40 | 104/120 | 0.00 | 9.14 | 58.6 | 74.5 | 4.53 | 4.49 |
| Hits regions | 0/40 | 96/120 | 0.00 | 1.93 | 34.1 | 37.8 | 6.77 | 4.91 |
| Q2 count | 0/40 | 62/120 | 0.00 | 0.00 | 23.1 | 32.7 | 6.75 | 5.90 |
| Q8 grouped count | 0/40 | 34/120 | 0.00 | 0.00 | 20.1 | 27.2 | 6.45 | 6.30 |
| Model nonempty | 0/40 | 102/120 | 0.00 | 0.14 | 4.4 | 5.9 | 4.24 | 3.09 |

## DuckDB guest activity

Medians of each counter separately. Effective cores divide guest CPU time by wall time for each call before taking the median.

| Query | Repeat reads | List reads | Repeat MiB | List MiB | Repeat CPU ms | List CPU ms | Repeat cores | List cores |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 1/40 | 120/120 | 0.00 | 2285.51 | 10059.0 | 18793.0 | 7.82 | 7.67 |
| Q14 distinct users by phrase | 28/40 | 119/120 | 1.76 | 118.40 | 7067.5 | 10693.8 | 7.74 | 7.73 |
| Q15 engine and phrase ranking | 0/40 | 120/120 | 0.00 | 31.60 | 4358.2 | 7516.7 | 7.67 | 7.58 |
| Q13 phrase ranking | 0/40 | 57/120 | 0.00 | 0.00 | 3400.3 | 5069.9 | 7.68 | 7.66 |
| Q9 distinct users by region | 0/40 | 118/120 | 0.00 | 44.90 | 3374.8 | 4601.2 | 7.72 | 7.65 |
| SF10 lineitem | 0/40 | 120/120 | 0.00 | 192.96 | 901.9 | 1834.5 | 7.80 | 7.12 |
| Q5 distinct users | 0/40 | 60/120 | 0.00 | 0.03 | 2477.3 | 3530.1 | 7.70 | 7.64 |
| Q6 distinct phrases | 0/40 | 46/120 | 0.00 | 0.00 | 3132.4 | 4152.0 | 7.66 | 7.65 |
| Title nonempty | 0/40 | 119/120 | 0.00 | 115.19 | 558.1 | 969.8 | 6.48 | 6.36 |
| URL nonempty | 0/40 | 120/120 | 0.00 | 108.27 | 329.1 | 724.7 | 6.54 | 6.16 |
| NYC taxi | 0/40 | 120/120 | 0.00 | 81.96 | 218.8 | 552.0 | 7.34 | 5.76 |
| Q11 distinct users by model | 1/40 | 120/120 | 0.00 | 16.71 | 928.6 | 1293.6 | 7.48 | 7.30 |
| Q8 grouped count | 0/40 | 74/120 | 0.00 | 1.71 | 179.5 | 342.5 | 6.37 | 5.76 |
| Q2 count | 0/40 | 58/120 | 0.00 | 0.00 | 167.4 | 309.5 | 6.40 | 5.97 |
| Q37 URL ranking | 0/40 | 99/120 | 0.00 | 17.35 | 227.5 | 347.5 | 4.12 | 4.09 |
| Q38 Title ranking | 0/40 | 116/120 | 0.00 | 17.30 | 143.2 | 206.1 | 4.11 | 4.30 |
| Hits regions | 0/40 | 120/120 | 0.00 | 5.14 | 64.2 | 90.1 | 5.90 | 5.39 |
| Model nonempty | 0/40 | 76/120 | 0.00 | 0.06 | 21.2 | 27.7 | 4.60 | 4.12 |

[Analysis](../../vm/query_locality.py) · [Per-query target gaps](distance48.md)
