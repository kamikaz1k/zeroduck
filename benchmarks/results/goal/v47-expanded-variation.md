## Variation across paired v47 and DuckDB runs

All pairs remain in each published result. This diagnostic shows how measured speedups vary with guest I/O, position in a pair and query order. Each ratio is the median paired DuckDB time divided by ZeroLang time. Times are in milliseconds. The ranges are inclusive quartiles.

The four count columns split pairs by positive changes in guest cgroup read bytes. The engine columns count reads by that engine alone. Host paging and caching are outside these counters. A run with no recorded guest read may still stall. The subsets can be very small and are observational. They cannot isolate the effect of a disk read. A dash means the subset is empty.

### v47-expanded

* Order A · 8 measured pairs per case · one-minute host load 12.3–38.0
* Order B · 8 measured pairs per case · one-minute host load 38.0–119.8

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.77× | 16 | 0 | 0 | 0 | 2.77× | — |
| Hits regions | 2.02× | 16 | 0 | 0 | 0 | 2.02× | — |
| SF10 lineitem | 2.67× | 16 | 0 | 0 | 0 | 2.67× | — |
| Q2 count | 7.38× | 16 | 0 | 0 | 0 | 7.38× | — |
| Q8 grouped count | 9.26× | 16 | 0 | 0 | 0 | 9.26× | — |
| URL nonempty | 5.07× | 16 | 0 | 0 | 0 | 5.07× | — |
| Title nonempty | 2.31× | 16 | 0 | 0 | 0 | 2.31× | — |
| Model nonempty | 4.38× | 16 | 0 | 0 | 0 | 4.38× | — |
| Q37 URL ranking | 1.90× | 16 | 0 | 0 | 0 | 1.90× | — |
| Q38 Title ranking | 2.70× | 16 | 0 | 0 | 0 | 2.70× | — |
| Q5 distinct users | 2.77× | 14 | 0 | 2 | 0 | 2.81× | 1.95× |
| Q6 distinct phrases | 1.62× | 15 | 0 | 1 | 0 | 1.69× | 1.56× |
| Q13 phrase ranking | 1.49× | 12 | 0 | 3 | 1 | 1.52× | 0.92× |
| Q21 URL contains | 3.53× | 13 | 0 | 1 | 2 | 3.16× | 4.23× |
| Q9 distinct users by region | 1.86× | 14 | 0 | 2 | 0 | 1.86× | 1.58× |
| Q11 distinct users by model | 2.18× | 16 | 0 | 0 | 0 | 2.18× | — |
| Q14 distinct users by phrase | 2.29× | 2 | 10 | 1 | 3 | 1.19× | 2.33× |
| Q15 engine and phrase ranking | 1.40× | 15 | 0 | 1 | 0 | 1.42× | 0.46× |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 13.5 (12.4–14.5) | 36.5 (34.0–41.8) | 2.77× | 2.69× | 2.59× | 3.08× |
| Hits regions | 4.8 (3.9–7.4) | 10.1 (8.0–14.7) | 2.12× | 1.92× | 2.06× | 1.97× |
| SF10 lineitem | 58.8 (42.0–75.9) | 136.1 (112.9–182.8) | 2.85× | 2.59× | 2.67× | 2.75× |
| Q2 count | 3.8 (3.6–4.0) | 28.1 (27.1–29.4) | 7.45× | 7.38× | 7.32× | 7.48× |
| Q8 grouped count | 3.3 (3.2–3.5) | 30.8 (28.3–32.9) | 9.34× | 9.20× | 9.45× | 9.25× |
| URL nonempty | 13.1 (11.2–17.8) | 63.1 (58.5–66.2) | 5.16× | 5.07× | 5.12× | 5.07× |
| Title nonempty | 46.2 (38.8–49.9) | 99.5 (84.7–115.5) | 2.42× | 1.94× | 2.03× | 2.37× |
| Model nonempty | 0.9 (0.9–1.0) | 4.1 (3.8–4.4) | 4.65× | 4.06× | 4.22× | 4.52× |
| Q37 URL ranking | 29.9 (25.1–32.7) | 56.9 (54.2–60.4) | 1.86× | 1.92× | 2.12× | 1.87× |
| Q38 Title ranking | 14.2 (13.1–15.6) | 38.6 (33.9–43.4) | 2.76× | 2.64× | 2.65× | 2.76× |
| Q5 distinct users | 114.2 (99.0–145.5) | 309.1 (286.5–363.4) | 2.76× | 2.88× | 2.88× | 2.64× |
| Q6 distinct phrases | 294.3 (272.1–340.1) | 504.9 (435.9–573.5) | 1.75× | 1.51× | 1.89× | 1.50× |
| Q13 phrase ranking | 336.2 (252.2–523.0) | 436.0 (374.7–571.8) | 1.78× | 1.30× | 1.49× | 1.42× |
| Q21 URL contains | 445.9 (404.6–563.1) | 1,573.6 (1,377.1–1,796.6) | 3.48× | 3.53× | 3.79× | 3.14× |
| Q9 distinct users by region | 270.3 (237.1–347.1) | 512.4 (459.5–649.2) | 2.09× | 1.67× | 1.86× | 1.89× |
| Q11 distinct users by model | 58.1 (54.0–74.8) | 141.2 (121.0–162.8) | 2.18× | 2.30× | 2.15× | 2.25× |
| Q14 distinct users by phrase | 515.7 (463.0–655.6) | 1,135.6 (861.9–1,837.4) | 2.46× | 1.80× | 2.29× | 2.20× |
| Q15 engine and phrase ranking | 446.0 (421.1–709.4) | 699.6 (611.5–957.6) | 1.57× | 1.30× | 1.57× | 1.23× |

[v47-expanded-load](v47-expanded-load.csv) · [v47-expanded-a](v47-expanded-a.csv) · [v47-expanded-b](v47-expanded-b.csv) · [v47-expanded-a-stats](v47-expanded-a-stats.csv) · [v47-expanded-b-stats](v47-expanded-b-stats.csv)

### v47-repeat-expanded

* Order A · 8 measured pairs per case · one-minute host load 18.4–54.9
* Order B · 8 measured pairs per case · one-minute host load 54.9–91.0

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.64× | 16 | 0 | 0 | 0 | 2.64× | — |
| Hits regions | 1.95× | 16 | 0 | 0 | 0 | 1.95× | — |
| SF10 lineitem | 2.58× | 16 | 0 | 0 | 0 | 2.58× | — |
| Q2 count | 6.61× | 15 | 0 | 1 | 0 | 6.66× | 6.44× |
| Q8 grouped count | 8.17× | 16 | 0 | 0 | 0 | 8.17× | — |
| URL nonempty | 5.01× | 16 | 0 | 0 | 0 | 5.01× | — |
| Title nonempty | 2.19× | 16 | 0 | 0 | 0 | 2.19× | — |
| Model nonempty | 4.62× | 16 | 0 | 0 | 0 | 4.62× | — |
| Q37 URL ranking | 2.01× | 16 | 0 | 0 | 0 | 2.01× | — |
| Q38 Title ranking | 2.64× | 16 | 0 | 0 | 0 | 2.64× | — |
| Q5 distinct users | 3.29× | 16 | 0 | 0 | 0 | 3.29× | — |
| Q6 distinct phrases | 1.46× | 16 | 0 | 0 | 0 | 1.46× | — |
| Q13 phrase ranking | 1.34× | 12 | 0 | 4 | 0 | 1.29× | 1.42× |
| Q21 URL contains | 4.53× | 12 | 0 | 2 | 2 | 4.75× | 3.56× |
| Q9 distinct users by region | 1.57× | 11 | 0 | 5 | 0 | 1.54× | 1.65× |
| Q11 distinct users by model | 2.44× | 16 | 0 | 0 | 0 | 2.44× | — |
| Q14 distinct users by phrase | 1.97× | 4 | 8 | 1 | 3 | 2.03× | 1.97× |
| Q15 engine and phrase ranking | 1.16× | 12 | 0 | 4 | 0 | 1.08× | 1.29× |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 12.7 (12.5–13.3) | 33.8 (32.5–34.6) | 2.64× | 2.63× | 2.54× | 2.64× |
| Hits regions | 4.7 (4.3–5.2) | 9.3 (8.8–9.7) | 2.09× | 1.78× | 1.94× | 1.98× |
| SF10 lineitem | 49.3 (46.2–54.8) | 126.4 (120.4–142.2) | 2.62× | 2.53× | 2.53× | 2.72× |
| Q2 count | 4.9 (4.0–5.3) | 31.8 (29.4–32.9) | 7.50× | 6.50× | 6.40× | 6.97× |
| Q8 grouped count | 3.8 (3.4–4.5) | 32.5 (29.7–37.2) | 8.06× | 8.71× | 8.17× | 8.52× |
| URL nonempty | 11.4 (10.8–14.1) | 57.9 (55.0–66.3) | 5.10× | 4.97× | 4.90× | 5.01× |
| Title nonempty | 41.9 (39.2–47.1) | 92.7 (89.4–99.8) | 2.22× | 2.17× | 2.23× | 2.18× |
| Model nonempty | 1.1 (1.0–1.1) | 4.9 (4.5–5.4) | 4.75× | 4.46× | 4.20× | 4.69× |
| Q37 URL ranking | 29.1 (26.8–35.0) | 58.6 (55.0–65.3) | 1.96× | 2.04× | 2.09× | 1.80× |
| Q38 Title ranking | 14.4 (12.3–17.7) | 38.0 (33.3–43.5) | 2.61× | 2.68× | 2.64× | 2.58× |
| Q5 distinct users | 165.6 (144.4–222.1) | 515.7 (437.1–803.8) | 3.98× | 2.90× | 3.29× | 3.14× |
| Q6 distinct phrases | 397.7 (335.7–887.4) | 549.1 (485.3–947.8) | 1.52× | 1.23× | 1.40× | 1.47× |
| Q13 phrase ranking | 682.5 (419.4–922.4) | 732.8 (520.0–1,307.6) | 1.38× | 1.34× | 0.97× | 1.84× |
| Q21 URL contains | 812.1 (691.6–1,011.0) | 3,509.2 (2,508.0–4,476.6) | 5.43× | 3.36× | 5.31× | 3.43× |
| Q9 distinct users by region | 548.1 (366.3–849.6) | 614.2 (572.5–872.1) | 1.71× | 1.00× | 1.37× | 1.61× |
| Q11 distinct users by model | 64.8 (59.5–83.0) | 155.7 (139.6–221.5) | 2.63× | 2.26× | 2.42× | 2.48× |
| Q14 distinct users by phrase | 706.0 (589.4–783.7) | 1,257.8 (1,088.6–1,611.7) | 2.53× | 1.55× | 1.71× | 2.35× |
| Q15 engine and phrase ranking | 655.0 (576.1–850.2) | 737.9 (710.5–939.3) | 1.19× | 1.16× | 1.16× | 1.17× |

[v47-repeat-expanded-load](v47-repeat-expanded-load.csv) · [v47-repeat-expanded-a](v47-repeat-expanded-a.csv) · [v47-repeat-expanded-b](v47-repeat-expanded-b.csv) · [v47-repeat-expanded-a-stats](v47-repeat-expanded-a-stats.csv) · [v47-repeat-expanded-b-stats](v47-repeat-expanded-b-stats.csv)

