### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.04 | 251.0 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | inline-seven | 28.00 | 131.1 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | span-int | 27.39 | 128.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 35.96 | 149.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | inline-seven | 12.80 | 58.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | span-int | 12.74 | 59.0 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 487.26 | 3744.0 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | inline-seven | 297.81 | 2215.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | span-int | 364.12 | 2597.3 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 429.90 | 3294.7 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | inline-seven | 299.04 | 2184.7 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | span-int | 291.17 | 2147.2 | 0.00 | 0 | 0/6 |
| large-4-exact | DuckDB | 56.65 | 408.5 | 0.00 | 0 | 0/6 |
| large-4-exact | inline-seven | 102.06 | 728.8 | 0.00 | 0 | 0/6 |
| large-4-exact | span-int | 101.82 | 693.8 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 123.85 | 911.5 | 0.00 | 0 | 0/6 |
| large-8-exact | inline-seven | 246.77 | 1843.1 | 0.00 | 0 | 0/6 |
| large-8-exact | span-int | 446.74 | 3287.7 | 0.00 | 0 | 0/6 |
| large-12-exact | DuckDB | 146.91 | 1078.6 | 0.00 | 0 | 0/6 |
| large-12-exact | inline-seven | 214.32 | 1584.6 | 0.00 | 0 | 0/6 |
| large-12-exact | span-int | 486.06 | 3583.6 | 0.00 | 0 | 0/6 |
| large-17-exact | DuckDB | 242.09 | 1862.0 | 0.00 | 0 | 0/6 |
| large-17-exact | inline-seven | 441.60 | 3353.8 | 0.00 | 0 | 0/6 |
| large-17-exact | span-int | 1205.92 | 9253.9 | 0.00 | 0 | 0/6 |
| large-24-exact | DuckDB | 273.35 | 2110.9 | 0.00 | 0 | 0/6 |
| large-24-exact | inline-seven | 544.95 | 4112.0 | 0.00 | 0 | 0/6 |
| large-24-exact | span-int | 1532.53 | 11677.0 | 0.00 | 0 | 0/6 |
| large-27-exact | DuckDB | 441.86 | 3389.6 | 0.00 | 0 | 0/6 |
| large-27-exact | inline-seven | 702.79 | 5419.0 | 0.00 | 0 | 0/6 |
| large-27-exact | span-int | 2093.91 | 15873.8 | 0.00 | 0 | 0/6 |
| short-le4-exact | DuckDB | 4.49 | 16.7 | 0.00 | 0 | 0/6 |
| short-le4-exact | inline-seven | 8.38 | 52.3 | 0.00 | 0 | 0/6 |
| short-le4-exact | span-int | 5.60 | 32.7 | 0.00 | 0 | 0/6 |
| short-be7-exact | DuckDB | 4.03 | 16.0 | 0.00 | 0 | 0/6 |
| short-be7-exact | inline-seven | 7.53 | 47.5 | 0.00 | 0 | 0/6 |
| short-be7-exact | span-int | 1.99 | 9.2 | 0.00 | 0 | 0/6 |
| short-be8-exact | DuckDB | 4.40 | 17.5 | 0.00 | 0 | 0/6 |
| short-be8-exact | inline-seven | 3.97 | 22.0 | 0.00 | 0 | 0/6 |
| short-be8-exact | span-int | 4.49 | 26.4 | 0.00 | 0 | 0/6 |
| short-utf8-exact | DuckDB | 5.12 | 18.5 | 0.00 | 0 | 0/6 |
| short-utf8-exact | inline-seven | 9.93 | 63.1 | 0.00 | 0 | 0/6 |
| short-utf8-exact | span-int | 3.06 | 14.9 | 0.00 | 0 | 0/6 |
| short-variable-exact | DuckDB | 4.91 | 19.8 | 0.00 | 0 | 0/6 |
| short-variable-exact | inline-seven | 7.53 | 47.1 | 0.00 | 0 | 0/6 |
| short-variable-exact | span-int | 4.22 | 23.3 | 0.00 | 0 | 0/6 |
| short-single-exact | DuckDB | 3.67 | 12.5 | 0.00 | 0 | 0/6 |
| short-single-exact | inline-seven | 1.43 | 5.2 | 0.00 | 0 | 0/6 |
| short-single-exact | span-int | 1.32 | 4.6 | 0.00 | 0 | 0/6 |
| self-hot-exact | DuckDB | 20.05 | 127.5 | 0.00 | 0 | 0/6 |
| self-hot-exact | inline-seven | 10.37 | 67.7 | 0.00 | 0 | 0/6 |
| self-hot-exact | span-int | 10.34 | 63.0 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 38.70 | 270.7 | 0.00 | 0 | 0/6 |
| self-many-exact | inline-seven | 35.23 | 251.9 | 0.00 | 0 | 0/6 |
| self-many-exact | span-int | 32.57 | 223.6 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | DuckDB | 5.68 | 24.7 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | inline-seven | 1.50 | 5.9 | 0.00 | 0 | 0/6 |
| exact-MobilePhoneModel-8 | span-int | 1.49 | 5.8 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 196.48 | 1269.5 | 0.00 | 0 | 0/6 |
| exact-Title-8 | inline-seven | 150.60 | 919.8 | 0.00 | 0 | 0/6 |
| exact-Title-8 | span-int | 136.62 | 892.7 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 141.71 | 968.4 | 0.00 | 0 | 0/6 |
| exact-URL-8 | inline-seven | 106.99 | 663.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | span-int | 123.86 | 736.4 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 161.10 | 1082.2 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | inline-seven | 112.56 | 664.3 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | span-int | 135.76 | 779.4 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 39.44 | 248.3 | 0.00 | 0 | 0/6 |
| phrases8 | inline-seven | 30.95 | 175.6 | 0.00 | 0 | 0/6 |
| phrases8 | span-int | 28.88 | 162.7 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1732.06 | 13136.5 | 5.90 | 0 | 5/6 |
| report-Q14-100 | inline-seven | 849.40 | 6191.9 | 0.00 | 0 | 0/6 |
| report-Q14-100 | span-int | 894.89 | 6702.5 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 639.55 | 4923.1 | 0.00 | 0 | 0/6 |
| report-Q15-100 | inline-seven | 444.55 | 3280.8 | 0.00 | 0 | 0/6 |
| report-Q15-100 | span-int | 507.71 | 3810.0 | 0.00 | 0 | 0/6 |

[inline47-a](inline47-a-stats.csv)
