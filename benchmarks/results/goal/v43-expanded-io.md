### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 37.64 | 275.7 | 0.00 | 0 | 0/8 |
| NYC taxi | v43 | 12.89 | 84.4 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 18.95 | 83.7 | 0.00 | 0 | 0/8 |
| Hits regions | v43 | 9.69 | 46.6 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 178.86 | 1397.9 | 0.00 | 0 | 0/8 |
| SF10 lineitem | v43 | 69.44 | 542.3 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 29.63 | 192.8 | 0.00 | 0 | 0/8 |
| Q2 count | v43 | 4.34 | 27.1 | 0.00 | 0 | 0/8 |
| Q8 grouped count | DuckDB | 28.85 | 183.8 | 0.00 | 0 | 0/8 |
| Q8 grouped count | v43 | 3.94 | 23.9 | 0.00 | 0 | 0/8 |
| URL nonempty | DuckDB | 64.55 | 426.5 | 0.00 | 0 | 0/8 |
| URL nonempty | v43 | 12.33 | 48.4 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 109.71 | 748.5 | 0.00 | 0 | 0/8 |
| Title nonempty | v43 | 43.00 | 238.3 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 4.88 | 21.9 | 0.00 | 0 | 0/8 |
| Model nonempty | v43 | 1.15 | 4.8 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 61.54 | 255.4 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v43 | 30.77 | 151.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 64.88 | 300.2 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v43 | 20.73 | 90.1 | 0.00 | 0 | 0/8 |
| Q5 distinct users | DuckDB | 569.10 | 4299.3 | 0.00 | 0 | 0/8 |
| Q5 distinct users | v43 | 290.50 | 2103.5 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 805.64 | 6149.3 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v43 | 501.19 | 3623.8 | 0.00 | 0 | 1/8 |
| Q13 phrase ranking | DuckDB | 644.16 | 4969.5 | 0.00 | 0 | 1/8 |
| Q13 phrase ranking | v43 | 446.36 | 3114.0 | 0.00 | 0 | 2/8 |
| Q21 URL contains | DuckDB | 1259.51 | 9828.2 | 0.00 | 0 | 3/8 |
| Q21 URL contains | v43 | 454.08 | 3544.6 | 0.00 | 0 | 3/8 |
| report-Q9-100 | DuckDB | 510.99 | 3948.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v43 | 938.34 | 7126.9 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 122.62 | 892.3 | 0.00 | 0 | 0/8 |
| report-Q11-100 | v43 | 162.58 | 1259.4 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 997.19 | 7626.1 | 1.65 | 0 | 5/8 |
| report-Q14-100 | v43 | 1388.65 | 10229.4 | 0.02 | 4 | 5/8 |
| report-Q15-100 | DuckDB | 659.60 | 5049.6 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v43 | 1144.57 | 8622.3 | 0.00 | 0 | 2/8 |

[v43-expanded-a](v43-expanded-a-stats.csv) · [v43-expanded-b](v43-expanded-b-stats.csv)
