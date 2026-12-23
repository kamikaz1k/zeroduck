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

### v47-direct

* Order A · 10 measured pairs per case · one-minute host load 93.4–106.0
* Order B · 10 measured pairs per case · one-minute host load 73.8–93.4

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.61× | 20 | 0 | 0 | 0 | 2.61× | — |
| Hits regions | 2.03× | 20 | 0 | 0 | 0 | 2.03× | — |
| SF10 lineitem | 2.68× | 20 | 0 | 0 | 0 | 2.68× | — |
| Q2 count | 7.29× | 20 | 0 | 0 | 0 | 7.29× | — |
| Q8 grouped count | 9.42× | 20 | 0 | 0 | 0 | 9.42× | — |
| URL nonempty | 5.78× | 20 | 0 | 0 | 0 | 5.78× | — |
| Title nonempty | 2.36× | 20 | 0 | 0 | 0 | 2.36× | — |
| Model nonempty | 4.37× | 20 | 0 | 0 | 0 | 4.37× | — |
| Q37 URL ranking | 1.97× | 20 | 0 | 0 | 0 | 1.97× | — |
| Q38 Title ranking | 2.68× | 19 | 0 | 1 | 0 | 2.68× | 3.03× |
| Q5 distinct users | 2.61× | 20 | 0 | 0 | 0 | 2.61× | — |
| Q6 distinct phrases | 1.28× | 18 | 0 | 2 | 0 | 1.36× | 0.41× |
| Q13 phrase ranking | 1.40× | 19 | 0 | 0 | 1 | 1.41× | 0.46× |
| Q21 URL contains | 3.38× | 13 | 1 | 5 | 1 | 3.48× | 3.28× |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 18.9 (14.1–29.2) | 52.9 (41.7–67.1) | 2.68× | 2.43× | 2.85× | 2.30× |
| Hits regions | 5.0 (4.9–6.3) | 10.4 (9.8–11.7) | 1.98× | 2.04× | 1.96× | 2.03× |
| SF10 lineitem | 57.4 (50.3–73.5) | 154.6 (133.6–197.7) | 2.64× | 2.68× | 2.73× | 2.62× |
| Q2 count | 4.3 (3.9–5.0) | 31.3 (28.6–35.6) | 7.30× | 7.29× | 7.29× | 7.38× |
| Q8 grouped count | 4.7 (4.1–5.2) | 46.8 (41.3–54.6) | 8.95× | 9.80× | 10.33× | 9.12× |
| URL nonempty | 18.6 (13.1–23.9) | 87.0 (77.3–135.9) | 6.38× | 5.03× | 5.66× | 5.78× |
| Title nonempty | 49.2 (45.0–63.2) | 124.3 (110.5–154.6) | 2.34× | 2.53× | 2.00× | 2.67× |
| Model nonempty | 1.5 (1.4–1.6) | 7.0 (6.3–8.4) | 4.63× | 4.34× | 4.34× | 4.76× |
| Q37 URL ranking | 35.7 (29.6–44.9) | 72.5 (60.8–78.9) | 2.15× | 1.83× | 2.07× | 1.78× |
| Q38 Title ranking | 14.6 (13.9–15.3) | 38.8 (36.2–41.9) | 2.62× | 2.68× | 2.68× | 2.65× |
| Q5 distinct users | 138.9 (125.8–190.9) | 368.8 (352.8–465.4) | 2.60× | 2.61× | 2.70× | 2.29× |
| Q6 distinct phrases | 398.6 (329.9–1,053.8) | 563.3 (447.8–809.2) | 1.40× | 1.08× | 1.59× | 0.85× |
| Q13 phrase ranking | 527.2 (434.9–704.0) | 810.8 (607.4–997.6) | 1.51× | 0.80× | 1.31× | 1.51× |
| Q21 URL contains | 529.9 (451.9–717.3) | 2,155.9 (1,610.8–3,213.6) | 3.04× | 3.81× | 2.75× | 3.59× |

[v47-direct-load](v47-direct-load.csv) · [v47-direct-a](v47-direct-a.csv) · [v47-direct-b](v47-direct-b.csv) · [v47-direct-a-stats](v47-direct-a-stats.csv) · [v47-direct-b-stats](v47-direct-b-stats.csv)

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

### v47-repeat-direct

* Order A · 10 measured pairs per case · one-minute host load 69.0–342.1
* Order B · 10 measured pairs per case · one-minute host load 292.5–350.3

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.93× | 20 | 0 | 0 | 0 | 2.93× | — |
| Hits regions | 1.88× | 20 | 0 | 0 | 0 | 1.88× | — |
| SF10 lineitem | 2.53× | 20 | 0 | 0 | 0 | 2.53× | — |
| Q2 count | 7.54× | 20 | 0 | 0 | 0 | 7.54× | — |
| Q8 grouped count | 9.80× | 20 | 0 | 0 | 0 | 9.80× | — |
| URL nonempty | 5.83× | 20 | 0 | 0 | 0 | 5.83× | — |
| Title nonempty | 2.08× | 20 | 0 | 0 | 0 | 2.08× | — |
| Model nonempty | 3.89× | 20 | 0 | 0 | 0 | 3.89× | — |
| Q37 URL ranking | 1.99× | 20 | 0 | 0 | 0 | 1.99× | — |
| Q38 Title ranking | 2.55× | 20 | 0 | 0 | 0 | 2.55× | — |
| Q5 distinct users | 1.31× | 20 | 0 | 0 | 0 | 1.31× | — |
| Q6 distinct phrases | 1.21× | 19 | 0 | 1 | 0 | 1.20× | 1.54× |
| Q13 phrase ranking | 1.67× | 18 | 0 | 2 | 0 | 1.80× | 1.10× |
| Q21 URL contains | 3.47× | 12 | 0 | 6 | 2 | 3.89× | 2.81× |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 22.7 (17.6–28.1) | 59.0 (49.2–79.0) | 3.34× | 2.68× | 2.68× | 3.51× |
| Hits regions | 7.3 (6.3–8.4) | 13.7 (12.2–15.4) | 1.85× | 1.92× | 1.91× | 1.88× |
| SF10 lineitem | 66.5 (56.1–99.5) | 159.7 (141.9–219.1) | 2.53× | 2.59× | 2.52× | 2.62× |
| Q2 count | 9.5 (7.4–13.6) | 73.6 (58.3–120.6) | 8.90× | 6.92× | 6.71× | 13.04× |
| Q8 grouped count | 4.7 (4.2–6.7) | 46.1 (39.2–92.6) | 9.32× | 9.95× | 9.29× | 10.11× |
| URL nonempty | 13.6 (11.8–18.5) | 76.2 (67.1–93.7) | 5.91× | 5.25× | 5.36× | 5.83× |
| Title nonempty | 62.7 (54.7–81.9) | 127.7 (109.6–177.1) | 2.37× | 1.97× | 2.27× | 1.83× |
| Model nonempty | 1.3 (1.1–1.6) | 4.9 (4.4–6.2) | 3.89× | 3.91× | 3.75× | 3.97× |
| Q37 URL ranking | 35.6 (31.2–46.8) | 73.1 (65.8–76.8) | 2.05× | 1.93× | 1.95× | 1.99× |
| Q38 Title ranking | 15.0 (14.1–21.9) | 39.3 (35.9–51.4) | 2.70× | 2.50× | 2.73× | 2.50× |
| Q5 distinct users | 368.4 (317.3–616.8) | 591.2 (476.9–929.0) | 2.00× | 1.24× | 1.13× | 1.49× |
| Q6 distinct phrases | 1,203.1 (599.5–2,269.0) | 962.1 (819.9–1,399.4) | 1.32× | 0.53× | 0.84× | 1.48× |
| Q13 phrase ranking | 604.5 (365.6–983.0) | 756.0 (582.5–1,399.8) | 1.80× | 1.48× | 1.55× | 1.81× |
| Q21 URL contains | 750.7 (508.7–1,861.9) | 2,342.5 (1,706.8–3,150.2) | 3.47× | 2.89× | 4.05× | 1.77× |

[v47-repeat-direct-load](v47-repeat-direct-load.csv) · [v47-repeat-direct-a](v47-repeat-direct-a.csv) · [v47-repeat-direct-b](v47-repeat-direct-b.csv) · [v47-repeat-direct-a-stats](v47-repeat-direct-a-stats.csv) · [v47-repeat-direct-b-stats](v47-repeat-direct-b-stats.csv)

### v47-third-expanded

* Order A · 8 measured pairs per case · one-minute host load 14.3–23.4
* Order B · 8 measured pairs per case · one-minute host load 15.6–20.2

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.42× | 16 | 0 | 0 | 0 | 2.42× | — |
| Hits regions | 2.04× | 16 | 0 | 0 | 0 | 2.04× | — |
| SF10 lineitem | 2.62× | 16 | 0 | 0 | 0 | 2.62× | — |
| Q2 count | 7.54× | 16 | 0 | 0 | 0 | 7.54× | — |
| Q8 grouped count | 8.89× | 16 | 0 | 0 | 0 | 8.89× | — |
| URL nonempty | 4.46× | 16 | 0 | 0 | 0 | 4.46× | — |
| Title nonempty | 2.17× | 16 | 0 | 0 | 0 | 2.17× | — |
| Model nonempty | 4.32× | 16 | 0 | 0 | 0 | 4.32× | — |
| Q37 URL ranking | 2.29× | 16 | 0 | 0 | 0 | 2.29× | — |
| Q38 Title ranking | 2.68× | 16 | 0 | 0 | 0 | 2.68× | — |
| Q5 distinct users | 2.69× | 16 | 0 | 0 | 0 | 2.69× | — |
| Q6 distinct phrases | 1.53× | 16 | 0 | 0 | 0 | 1.53× | — |
| Q13 phrase ranking | 1.51× | 10 | 0 | 6 | 0 | 1.63× | 1.27× |
| Q21 URL contains | 3.35× | 12 | 1 | 1 | 2 | 3.35× | 3.51× |
| Q9 distinct users by region | 1.81× | 14 | 0 | 2 | 0 | 1.81× | 1.59× |
| Q11 distinct users by model | 2.29× | 16 | 0 | 0 | 0 | 2.29× | — |
| Q14 distinct users by phrase | 2.22× | 7 | 6 | 0 | 3 | 2.18× | 2.52× |
| Q15 engine and phrase ranking | 1.55× | 16 | 0 | 0 | 0 | 1.55× | — |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 20.7 (15.8–29.6) | 48.4 (39.6–60.0) | 2.43× | 2.30× | 2.38× | 2.51× |
| Hits regions | 6.4 (5.4–7.8) | 11.3 (10.4–15.8) | 2.13× | 1.89× | 1.93× | 2.33× |
| SF10 lineitem | 51.5 (49.1–63.5) | 135.5 (125.2–169.6) | 2.62× | 2.57× | 2.72× | 2.36× |
| Q2 count | 3.6 (3.4–3.7) | 27.2 (25.9–28.3) | 7.54× | 7.54× | 7.53× | 7.54× |
| Q8 grouped count | 3.4 (3.2–5.6) | 30.7 (26.8–50.5) | 8.89× | 8.65× | 8.94× | 8.89× |
| URL nonempty | 10.7 (10.4–18.1) | 55.3 (46.6–62.1) | 4.50× | 4.40× | 4.05× | 4.50× |
| Title nonempty | 44.2 (37.9–51.2) | 90.4 (82.4–120.6) | 2.19× | 2.11× | 2.19× | 2.12× |
| Model nonempty | 1.0 (0.9–1.0) | 4.1 (3.8–4.3) | 4.54× | 4.29× | 4.06× | 4.33× |
| Q37 URL ranking | 28.7 (25.3–33.3) | 66.8 (59.3–76.8) | 2.43× | 2.23× | 2.42× | 2.13× |
| Q38 Title ranking | 13.2 (12.5–14.8) | 33.9 (33.3–40.0) | 2.64× | 2.72× | 2.72× | 2.64× |
| Q5 distinct users | 131.9 (108.5–143.6) | 344.3 (300.2–390.3) | 2.78× | 2.65× | 2.53× | 2.73× |
| Q6 distinct phrases | 321.3 (270.6–426.4) | 475.1 (424.7–673.4) | 1.82× | 1.40× | 1.78× | 1.29× |
| Q13 phrase ranking | 326.9 (292.5–430.9) | 518.9 (410.7–594.3) | 1.67× | 1.36× | 1.51× | 1.47× |
| Q21 URL contains | 482.6 (391.6–602.6) | 1,521.3 (1,336.1–2,041.3) | 3.00× | 3.51× | 2.80× | 3.73× |
| Q9 distinct users by region | 276.0 (243.1–508.7) | 566.1 (447.6–719.0) | 2.33× | 1.31× | 2.05× | 1.73× |
| Q11 distinct users by model | 53.9 (50.0–60.7) | 124.4 (114.1–127.3) | 2.29× | 2.29× | 2.23× | 2.29× |
| Q14 distinct users by phrase | 424.6 (398.2–506.7) | 1,099.3 (868.3–1,562.1) | 2.72× | 1.98× | 2.55× | 2.17× |
| Q15 engine and phrase ranking | 391.1 (364.9–462.1) | 617.6 (563.4–681.0) | 1.50× | 1.58× | 1.58× | 1.55× |

[v47-third-expanded-load](v47-third-expanded-load.csv) · [v47-third-expanded-a](v47-third-expanded-a.csv) · [v47-third-expanded-b](v47-third-expanded-b.csv) · [v47-third-expanded-a-stats](v47-third-expanded-a-stats.csv) · [v47-third-expanded-b-stats](v47-third-expanded-b-stats.csv)

### v47-third-direct

* Order A · 10 measured pairs per case · one-minute host load 13.9–17.4
* Order B · 10 measured pairs per case · one-minute host load 16.5–17.9

| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 2.67× | 20 | 0 | 0 | 0 | 2.67× | — |
| Hits regions | 1.98× | 20 | 0 | 0 | 0 | 1.98× | — |
| SF10 lineitem | 2.78× | 19 | 1 | 0 | 0 | 2.82× | 1.81× |
| Q2 count | 7.80× | 20 | 0 | 0 | 0 | 7.80× | — |
| Q8 grouped count | 8.67× | 20 | 0 | 0 | 0 | 8.67× | — |
| URL nonempty | 5.14× | 20 | 0 | 0 | 0 | 5.14× | — |
| Title nonempty | 2.03× | 20 | 0 | 0 | 0 | 2.03× | — |
| Model nonempty | 4.09× | 20 | 0 | 0 | 0 | 4.09× | — |
| Q37 URL ranking | 2.09× | 20 | 0 | 0 | 0 | 2.09× | — |
| Q38 Title ranking | 2.65× | 20 | 0 | 0 | 0 | 2.65× | — |
| Q5 distinct users | 2.78× | 20 | 0 | 0 | 0 | 2.78× | — |
| Q6 distinct phrases | 1.65× | 20 | 0 | 0 | 0 | 1.65× | — |
| Q13 phrase ranking | 1.64× | 18 | 0 | 2 | 0 | 1.59× | 1.81× |
| Q21 URL contains | 3.19× | 16 | 0 | 2 | 2 | 3.33× | 2.73× |

| Case | ZeroLang median (middle half) | DuckDB median (middle half) | ZeroLang first | DuckDB first | Order A | Order B |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 12.1 (11.3–17.7) | 33.4 (30.5–39.0) | 2.73× | 2.60× | 2.60× | 2.71× |
| Hits regions | 5.9 (5.2–8.2) | 11.7 (10.4–12.7) | 1.85× | 2.07× | 1.70× | 2.11× |
| SF10 lineitem | 47.9 (45.9–51.6) | 129.7 (124.5–143.9) | 2.83× | 2.66× | 2.69× | 2.87× |
| Q2 count | 3.8 (3.5–4.2) | 28.2 (26.4–31.5) | 8.19× | 7.39× | 7.56× | 8.10× |
| Q8 grouped count | 3.3 (3.1–3.7) | 29.9 (27.3–35.5) | 8.79× | 8.53× | 8.55× | 8.79× |
| URL nonempty | 11.3 (10.5–12.6) | 56.5 (50.1–60.1) | 5.21× | 4.46× | 4.55× | 5.35× |
| Title nonempty | 39.8 (37.7–48.9) | 83.5 (78.7–93.5) | 2.04× | 2.02× | 2.05× | 2.00× |
| Model nonempty | 1.1 (1.1–1.2) | 4.7 (4.0–5.0) | 4.21× | 3.94× | 3.64× | 4.40× |
| Q37 URL ranking | 26.4 (25.6–26.9) | 54.3 (52.6–59.2) | 2.07× | 2.10× | 2.09× | 2.06× |
| Q38 Title ranking | 14.0 (13.2–17.5) | 40.3 (36.1–50.5) | 2.60× | 2.66× | 2.60× | 2.67× |
| Q5 distinct users | 117.1 (107.9–124.3) | 320.5 (297.4–377.5) | 2.91× | 2.76× | 2.76× | 2.83× |
| Q6 distinct phrases | 278.7 (261.0–317.5) | 440.2 (396.4–527.8) | 1.81× | 1.36× | 1.51× | 1.81× |
| Q13 phrase ranking | 266.8 (252.2–309.6) | 430.4 (392.9–526.1) | 1.54× | 1.68× | 1.64× | 1.62× |
| Q21 URL contains | 424.5 (378.2–581.9) | 1,446.4 (1,299.8–1,655.3) | 3.19× | 3.33× | 3.10× | 3.33× |

[v47-third-direct-load](v47-third-direct-load.csv) · [v47-third-direct-a](v47-third-direct-a.csv) · [v47-third-direct-b](v47-third-direct-b.csv) · [v47-third-direct-a-stats](v47-third-direct-a-stats.csv) · [v47-third-direct-b-stats](v47-third-direct-b-stats.csv)

