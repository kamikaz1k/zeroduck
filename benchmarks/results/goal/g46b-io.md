### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Hits regions | DuckDB | 10.39 | 59.9 | 0.00 | 0 | 0/10 |
| Hits regions | group-nonempty | 4.56 | 31.0 | 0.00 | 0 | 0/10 |
| Hits regions | group-runs | 4.53 | 30.8 | 0.00 | 0 | 0/10 |
| Hits regions | measure-skip | 4.66 | 31.1 | 0.00 | 0 | 0/10 |
| Hits regions | v45 | 4.75 | 31.1 | 0.00 | 0 | 0/10 |
| Q8 grouped count | DuckDB | 27.63 | 180.1 | 0.00 | 0 | 0/10 |
| Q8 grouped count | group-nonempty | 3.30 | 20.8 | 0.00 | 0 | 0/10 |
| Q8 grouped count | group-runs | 3.13 | 20.1 | 0.00 | 0 | 0/10 |
| Q8 grouped count | measure-skip | 3.03 | 18.9 | 0.00 | 0 | 0/10 |
| Q8 grouped count | v45 | 2.96 | 19.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | DuckDB | 56.05 | 226.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | group-nonempty | 27.95 | 129.5 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | group-runs | 27.92 | 129.4 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | measure-skip | 26.90 | 125.8 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | v45 | 27.39 | 124.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 32.31 | 137.5 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | group-nonempty | 13.06 | 59.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | group-runs | 12.87 | 59.0 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | measure-skip | 12.81 | 58.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | v45 | 13.01 | 59.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 387.85 | 2982.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | group-nonempty | 248.22 | 1738.0 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | group-runs | 256.27 | 1804.4 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | measure-skip | 245.43 | 1728.2 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | v45 | 248.49 | 1747.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 441.59 | 3387.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | group-nonempty | 280.31 | 1812.8 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | group-runs | 289.69 | 1908.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | measure-skip | 304.63 | 2019.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | v45 | 315.47 | 2008.2 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 421.70 | 3254.1 | 0.00 | 0 | 1/10 |
| report-Q9-100 | group-nonempty | 229.03 | 1583.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-runs | 239.01 | 1620.9 | 0.00 | 0 | 0/10 |
| report-Q9-100 | measure-skip | 236.00 | 1624.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 247.45 | 1703.5 | 0.00 | 0 | 0/10 |
| report-Q11-100 | DuckDB | 123.71 | 926.5 | 0.00 | 0 | 0/10 |
| report-Q11-100 | group-nonempty | 69.55 | 514.5 | 0.00 | 0 | 0/10 |
| report-Q11-100 | group-runs | 69.21 | 501.3 | 0.00 | 0 | 0/10 |
| report-Q11-100 | measure-skip | 63.76 | 467.4 | 0.00 | 0 | 0/10 |
| report-Q11-100 | v45 | 62.67 | 459.0 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1028.58 | 7759.1 | 29.87 | 0 | 8/10 |
| report-Q14-100 | group-nonempty | 514.95 | 3565.1 | 0.00 | 0 | 3/10 |
| report-Q14-100 | group-runs | 484.75 | 3304.5 | 0.00 | 0 | 0/10 |
| report-Q14-100 | measure-skip | 484.38 | 3319.8 | 0.00 | 0 | 0/10 |
| report-Q14-100 | v45 | 466.61 | 3165.6 | 0.00 | 0 | 1/10 |
| report-Q15-100 | DuckDB | 595.55 | 4564.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | group-nonempty | 413.72 | 2802.0 | 0.00 | 0 | 0/10 |
| report-Q15-100 | group-runs | 445.14 | 3085.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | measure-skip | 424.64 | 2865.9 | 0.00 | 0 | 1/10 |
| report-Q15-100 | v45 | 491.70 | 3383.3 | 0.00 | 0 | 1/10 |
| report-Q9-8 | DuckDB | 32.63 | 202.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-nonempty | 28.01 | 145.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-runs | 27.30 | 138.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | measure-skip | 27.77 | 141.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 27.61 | 141.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 12.89 | 66.4 | 0.00 | 0 | 0/10 |
| report-Q11-8 | group-nonempty | 9.87 | 50.0 | 0.00 | 0 | 0/10 |
| report-Q11-8 | group-runs | 9.67 | 49.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | measure-skip | 9.94 | 50.4 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 9.80 | 50.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 76.52 | 520.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | group-nonempty | 50.58 | 253.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | group-runs | 51.59 | 259.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | measure-skip | 54.17 | 280.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 54.33 | 291.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 55.98 | 372.6 | 0.00 | 0 | 0/10 |
| report-Q15-8 | group-nonempty | 53.31 | 261.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | group-runs | 55.23 | 275.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | measure-skip | 56.27 | 274.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | v45 | 55.14 | 277.1 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.20 | 37.6 | 0.00 | 0 | 0/10 |
| composite-hot | group-nonempty | 5.66 | 36.4 | 0.00 | 0 | 0/10 |
| composite-hot | group-runs | 5.66 | 37.5 | 0.00 | 0 | 0/10 |
| composite-hot | measure-skip | 5.48 | 35.9 | 0.00 | 0 | 0/10 |
| composite-hot | v45 | 5.47 | 37.2 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 17.99 | 111.1 | 0.00 | 0 | 0/10 |
| composite-one | group-nonempty | 19.85 | 128.0 | 0.00 | 0 | 0/10 |
| composite-one | group-runs | 19.93 | 130.3 | 0.00 | 0 | 0/10 |
| composite-one | measure-skip | 19.88 | 130.5 | 0.00 | 0 | 0/10 |
| composite-one | v45 | 20.09 | 131.7 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 19.21 | 124.1 | 0.00 | 0 | 0/10 |
| composite-wide | group-nonempty | 31.56 | 186.6 | 0.00 | 0 | 0/10 |
| composite-wide | group-runs | 29.41 | 168.8 | 0.00 | 0 | 0/10 |
| composite-wide | measure-skip | 31.39 | 175.6 | 0.00 | 0 | 0/10 |
| composite-wide | v45 | 32.50 | 176.4 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 11.11 | 46.8 | 0.00 | 0 | 0/10 |
| composite-sparse | group-nonempty | 12.31 | 67.5 | 0.00 | 0 | 0/10 |
| composite-sparse | group-runs | 12.35 | 79.5 | 0.00 | 0 | 0/10 |
| composite-sparse | measure-skip | 18.76 | 91.7 | 0.00 | 0 | 0/10 |
| composite-sparse | v45 | 17.11 | 96.6 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 19.47 | 127.2 | 0.00 | 0 | 0/10 |
| pairs-runs | group-nonempty | 8.69 | 53.2 | 0.00 | 0 | 0/10 |
| pairs-runs | group-runs | 8.80 | 49.2 | 0.00 | 0 | 0/10 |
| pairs-runs | measure-skip | 8.95 | 54.5 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 8.67 | 52.3 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 30.06 | 209.1 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-nonempty | 23.00 | 130.8 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-runs | 22.95 | 131.8 | 0.00 | 0 | 0/10 |
| pairs-shuffled | measure-skip | 21.78 | 127.1 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 23.75 | 138.1 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 28.02 | 183.3 | 0.00 | 0 | 0/10 |
| distinct-one | group-nonempty | 23.03 | 147.0 | 0.00 | 0 | 0/10 |
| distinct-one | group-runs | 22.99 | 143.4 | 0.00 | 0 | 0/10 |
| distinct-one | measure-skip | 22.56 | 141.7 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 22.75 | 142.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 6.88 | 34.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | group-nonempty | 6.58 | 35.2 | 0.00 | 0 | 0/10 |
| distinct-sparse | group-runs | 6.81 | 38.6 | 0.00 | 0 | 0/10 |
| distinct-sparse | measure-skip | 7.22 | 39.8 | 0.00 | 0 | 0/10 |
| distinct-sparse | v45 | 7.12 | 40.6 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 19.89 | 119.7 | 0.00 | 0 | 0/10 |
| distinct-hot | group-nonempty | 9.39 | 53.4 | 0.00 | 0 | 0/10 |
| distinct-hot | group-runs | 9.93 | 57.4 | 0.00 | 0 | 0/10 |
| distinct-hot | measure-skip | 10.43 | 61.6 | 0.00 | 0 | 0/10 |
| distinct-hot | v45 | 10.52 | 61.9 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 21.17 | 129.5 | 0.00 | 0 | 0/10 |
| distinct-wide | group-nonempty | 14.88 | 97.0 | 0.00 | 0 | 0/10 |
| distinct-wide | group-runs | 15.06 | 101.6 | 0.00 | 0 | 0/10 |
| distinct-wide | measure-skip | 11.58 | 68.1 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 15.80 | 105.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 166.65 | 1087.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | group-nonempty | 129.93 | 735.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | group-runs | 134.35 | 798.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | measure-skip | 132.21 | 734.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | v45 | 135.39 | 785.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 193.15 | 1275.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | group-nonempty | 178.63 | 1053.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | group-runs | 153.09 | 883.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | measure-skip | 149.07 | 838.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | v45 | 138.14 | 814.5 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 23.09 | 141.6 | 0.00 | 0 | 0/10 |
| self-hot-group | group-nonempty | 15.34 | 101.4 | 0.00 | 0 | 0/10 |
| self-hot-group | group-runs | 14.72 | 98.2 | 0.00 | 0 | 0/10 |
| self-hot-group | measure-skip | 14.54 | 101.8 | 0.00 | 0 | 0/10 |
| self-hot-group | v45 | 14.81 | 96.5 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 8.86 | 48.6 | 0.00 | 0 | 0/10 |
| self-dict-group | group-nonempty | 4.95 | 29.2 | 0.00 | 0 | 0/10 |
| self-dict-group | group-runs | 4.59 | 29.4 | 0.00 | 0 | 0/10 |
| self-dict-group | measure-skip | 4.76 | 29.9 | 0.00 | 0 | 0/10 |
| self-dict-group | v45 | 4.35 | 27.6 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 45.26 | 314.4 | 0.00 | 0 | 0/10 |
| self-many-group | group-nonempty | 52.41 | 345.4 | 0.00 | 0 | 0/10 |
| self-many-group | group-runs | 50.94 | 343.8 | 0.00 | 0 | 0/10 |
| self-many-group | measure-skip | 49.06 | 325.6 | 0.00 | 0 | 0/10 |
| self-many-group | v45 | 49.62 | 328.1 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 19.77 | 125.0 | 0.00 | 0 | 0/10 |
| self-spread-group | group-nonempty | 12.80 | 87.9 | 0.00 | 0 | 0/10 |
| self-spread-group | group-runs | 13.71 | 93.0 | 0.00 | 0 | 0/10 |
| self-spread-group | measure-skip | 14.67 | 92.9 | 0.00 | 0 | 0/10 |
| self-spread-group | v45 | 15.37 | 102.8 | 0.00 | 0 | 0/10 |

[g46b](g46b-stats.csv)
