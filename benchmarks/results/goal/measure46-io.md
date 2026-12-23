### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 31.13 | 224.1 | 0.00 | 0 | 0/8 |
| NYC taxi | dict-direct | 10.41 | 78.0 | 0.00 | 0 | 0/8 |
| NYC taxi | measure-skip | 10.40 | 78.9 | 0.00 | 0 | 0/8 |
| NYC taxi | v45 | 10.22 | 76.7 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 119.25 | 931.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | dict-direct | 44.24 | 337.6 | 0.00 | 0 | 0/8 |
| SF10 lineitem | measure-skip | 44.19 | 333.9 | 0.00 | 0 | 0/8 |
| SF10 lineitem | v45 | 41.69 | 328.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 61.78 | 232.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | dict-direct | 26.32 | 122.5 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | measure-skip | 26.67 | 124.1 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v45 | 28.32 | 133.4 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 41.98 | 184.1 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | dict-direct | 15.75 | 71.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | measure-skip | 15.25 | 68.8 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v45 | 15.60 | 68.2 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 576.13 | 4430.1 | 0.00 | 0 | 0/8 |
| report-Q15-100 | dict-direct | 440.80 | 2949.7 | 0.00 | 0 | 0/8 |
| report-Q15-100 | measure-skip | 451.19 | 3119.1 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v45 | 467.13 | 3231.1 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 111.37 | 839.4 | 0.00 | 0 | 0/8 |
| report-Q11-100 | dict-direct | 53.71 | 383.8 | 0.00 | 0 | 0/8 |
| report-Q11-100 | measure-skip | 62.56 | 448.8 | 0.00 | 0 | 0/8 |
| report-Q11-100 | v45 | 61.84 | 452.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 59.11 | 377.3 | 0.00 | 0 | 0/8 |
| report-Q15-8 | dict-direct | 55.75 | 273.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | measure-skip | 55.69 | 274.0 | 0.00 | 0 | 0/8 |
| report-Q15-8 | v45 | 55.43 | 274.6 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 12.37 | 66.8 | 0.00 | 0 | 0/8 |
| report-Q11-8 | dict-direct | 8.82 | 43.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | measure-skip | 9.89 | 50.8 | 0.00 | 0 | 0/8 |
| report-Q11-8 | v45 | 10.45 | 50.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 72.38 | 479.2 | 0.00 | 0 | 0/8 |
| report-Q14-8 | dict-direct | 50.74 | 254.6 | 0.00 | 0 | 0/8 |
| report-Q14-8 | measure-skip | 51.65 | 259.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | v45 | 51.28 | 257.2 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 8.67 | 43.9 | 0.00 | 0 | 0/8 |
| composite-hot | dict-direct | 6.69 | 39.2 | 0.00 | 0 | 0/8 |
| composite-hot | measure-skip | 7.07 | 45.4 | 0.00 | 0 | 0/8 |
| composite-hot | v45 | 6.73 | 42.8 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 17.03 | 108.7 | 0.00 | 0 | 0/8 |
| composite-one | dict-direct | 20.03 | 126.9 | 0.00 | 0 | 0/8 |
| composite-one | measure-skip | 20.16 | 133.1 | 0.00 | 0 | 0/8 |
| composite-one | v45 | 20.29 | 131.8 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 18.03 | 111.9 | 0.00 | 0 | 0/8 |
| composite-wide | dict-direct | 29.13 | 169.6 | 0.00 | 0 | 0/8 |
| composite-wide | measure-skip | 28.66 | 163.3 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 29.87 | 171.1 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 5.52 | 28.5 | 0.00 | 0 | 0/8 |
| composite-sparse | dict-direct | 5.80 | 33.1 | 0.00 | 0 | 0/8 |
| composite-sparse | measure-skip | 5.96 | 33.5 | 0.00 | 0 | 0/8 |
| composite-sparse | v45 | 5.79 | 33.5 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 27.33 | 184.0 | 0.00 | 0 | 0/8 |
| distinct-one | dict-direct | 22.74 | 143.4 | 0.00 | 0 | 0/8 |
| distinct-one | measure-skip | 22.72 | 141.4 | 0.00 | 0 | 0/8 |
| distinct-one | v45 | 23.03 | 142.8 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 20.76 | 133.1 | 0.00 | 0 | 0/8 |
| distinct-hot | dict-direct | 9.67 | 58.7 | 0.00 | 0 | 0/8 |
| distinct-hot | measure-skip | 9.60 | 56.8 | 0.00 | 0 | 0/8 |
| distinct-hot | v45 | 9.49 | 54.4 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 18.35 | 112.1 | 0.00 | 0 | 0/8 |
| distinct-wide | dict-direct | 14.14 | 86.9 | 0.00 | 0 | 0/8 |
| distinct-wide | measure-skip | 12.46 | 82.0 | 0.00 | 0 | 0/8 |
| distinct-wide | v45 | 14.71 | 96.2 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 5.94 | 31.3 | 0.00 | 0 | 0/8 |
| distinct-sparse | dict-direct | 6.46 | 36.7 | 0.00 | 0 | 0/8 |
| distinct-sparse | measure-skip | 6.39 | 36.7 | 0.00 | 0 | 0/8 |
| distinct-sparse | v45 | 6.21 | 35.5 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 770.59 | 5957.4 | 0.35 | 0 | 5/8 |
| report-Q14-100 | dict-direct | 460.69 | 3119.2 | 0.00 | 0 | 0/8 |
| report-Q14-100 | measure-skip | 444.88 | 3000.1 | 0.00 | 0 | 0/8 |
| report-Q14-100 | v45 | 466.49 | 3120.8 | 0.00 | 0 | 0/8 |

[measure46](measure46-stats.csv)
