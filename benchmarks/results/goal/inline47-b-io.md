### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 64.37 | 266.3 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | inline-seven | 37.27 | 178.0 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | span-int | 31.27 | 141.7 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 36.04 | 145.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | inline-seven | 15.03 | 64.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | span-int | 14.37 | 65.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 564.76 | 4355.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | inline-seven | 308.53 | 2299.7 | 0.00 | 0 | 1/6 |
| Q6 distinct phrases | span-int | 338.51 | 2483.3 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 594.94 | 4580.6 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | inline-seven | 327.63 | 2417.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | span-int | 480.58 | 3619.0 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 678.71 | 5245.8 | 0.00 | 0 | 0/6 |
| report-Q15-100 | inline-seven | 430.62 | 3192.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | span-int | 517.09 | 3822.4 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1050.74 | 8138.4 | 10.59 | 0 | 5/6 |
| report-Q14-100 | inline-seven | 665.19 | 4929.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | span-int | 546.12 | 4072.2 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 84.26 | 543.5 | 0.00 | 0 | 0/6 |
| phrases8 | inline-seven | 51.90 | 282.9 | 0.00 | 0 | 0/6 |
| phrases8 | span-int | 49.16 | 302.5 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 178.54 | 1217.3 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | inline-seven | 149.40 | 916.1 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | span-int | 206.09 | 1290.5 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 198.03 | 1298.1 | 0.00 | 0 | 0/6 |
| exact-URL-8 | inline-seven | 137.80 | 841.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | span-int | 259.57 | 1697.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 169.76 | 1123.9 | 0.00 | 0 | 0/6 |
| exact-Title-8 | inline-seven | 119.94 | 761.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | span-int | 127.85 | 764.6 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | DuckDB | 5.81 | 24.6 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | inline-seven | 1.49 | 5.8 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | span-int | 1.49 | 5.8 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 50.42 | 341.3 | 0.00 | 0 | 0/6 |
| self-many-exact | inline-seven | 34.77 | 243.5 | 0.00 | 0 | 0/6 |
| self-many-exact | span-int | 38.16 | 269.4 | 0.00 | 0 | 0/6 |
| self-hot-exact | DuckDB | 23.24 | 142.8 | 0.00 | 0 | 0/6 |
| self-hot-exact | inline-seven | 10.32 | 68.6 | 0.00 | 0 | 0/6 |
| self-hot-exact | span-int | 10.77 | 69.0 | 0.00 | 0 | 0/6 |
| short-single-exact | DuckDB | 3.39 | 12.6 | 0.00 | 0 | 0/6 |
| short-single-exact | inline-seven | 1.40 | 5.3 | 0.00 | 0 | 0/6 |
| short-single-exact | span-int | 1.38 | 4.9 | 0.00 | 0 | 0/6 |
| short-variable-exact | DuckDB | 5.27 | 22.1 | 0.00 | 0 | 0/6 |
| short-variable-exact | inline-seven | 7.40 | 42.3 | 0.00 | 0 | 0/6 |
| short-variable-exact | span-int | 4.41 | 24.0 | 0.00 | 0 | 0/6 |
| short-utf8-exact | DuckDB | 4.65 | 18.5 | 0.00 | 0 | 0/6 |
| short-utf8-exact | inline-seven | 8.01 | 49.5 | 0.00 | 0 | 0/6 |
| short-utf8-exact | span-int | 2.78 | 13.1 | 0.00 | 0 | 0/6 |
| short-be8-exact | DuckDB | 4.01 | 16.0 | 0.00 | 0 | 0/6 |
| short-be8-exact | inline-seven | 3.60 | 21.2 | 0.00 | 0 | 0/6 |
| short-be8-exact | span-int | 3.47 | 20.6 | 0.00 | 0 | 0/6 |
| short-be7-exact | DuckDB | 4.41 | 17.1 | 0.00 | 0 | 0/6 |
| short-be7-exact | inline-seven | 7.21 | 45.9 | 0.00 | 0 | 0/6 |
| short-be7-exact | span-int | 2.20 | 9.4 | 0.00 | 0 | 0/6 |
| short-le4-exact | DuckDB | 5.32 | 22.5 | 0.00 | 0 | 0/6 |
| short-le4-exact | inline-seven | 9.93 | 63.9 | 0.00 | 0 | 0/6 |
| short-le4-exact | span-int | 6.18 | 34.9 | 0.00 | 0 | 0/6 |
| large-27-exact | DuckDB | 363.74 | 2743.0 | 0.00 | 0 | 0/6 |
| large-27-exact | inline-seven | 672.96 | 5077.9 | 0.00 | 0 | 0/6 |
| large-27-exact | span-int | 2465.86 | 18687.9 | 0.00 | 0 | 0/6 |
| large-24-exact | DuckDB | 289.15 | 2235.7 | 0.00 | 0 | 0/6 |
| large-24-exact | inline-seven | 517.86 | 3928.5 | 0.00 | 0 | 0/6 |
| large-24-exact | span-int | 1632.05 | 12506.9 | 0.00 | 0 | 0/6 |
| large-17-exact | DuckDB | 213.79 | 1645.8 | 0.00 | 0 | 0/6 |
| large-17-exact | inline-seven | 297.13 | 2220.4 | 0.00 | 0 | 0/6 |
| large-17-exact | span-int | 824.67 | 6237.8 | 0.00 | 0 | 0/6 |
| large-12-exact | DuckDB | 133.98 | 1025.7 | 0.00 | 0 | 0/6 |
| large-12-exact | inline-seven | 205.79 | 1490.2 | 0.00 | 0 | 0/6 |
| large-12-exact | span-int | 668.80 | 5049.9 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 78.82 | 578.5 | 0.00 | 0 | 0/6 |
| large-8-exact | inline-seven | 130.16 | 923.9 | 0.00 | 0 | 0/6 |
| large-8-exact | span-int | 229.31 | 1634.8 | 0.00 | 0 | 0/6 |
| large-4-exact | DuckDB | 43.92 | 289.7 | 0.00 | 0 | 0/6 |
| large-4-exact | inline-seven | 82.91 | 536.1 | 0.00 | 0 | 0/6 |
| large-4-exact | span-int | 127.83 | 881.6 | 0.00 | 0 | 0/6 |

[inline47-b](inline47-b-stats.csv)
