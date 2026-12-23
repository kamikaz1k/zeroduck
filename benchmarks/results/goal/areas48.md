# Worker scratch at the end of a successful request

Run separately from timing, 2 times per query. Results are compared to the corresponding DuckDB answers. Each cell is the mean resident MiB in the indicated region across all surviving worker mappings at that point. A zero can mean that a separate worker process has already exited. Each request has a new address space. Only the 656 MiB worker mappings remaining in the coordinator are included. Helpers with their own guarded mapping and the shared key and pair records are excluded. These are snapshots of page residency. They do not measure execution time, writes or page faults. [Linux mincore](https://man7.org/linux/man-pages/man2/mincore.2.html) · [One MiB bins](areas48.csv) · [Result checks](areas48.err)

| Query | Maps | Total | 0–16 | 16–32 | 32–160 | 160–288 | 288–416 | 416–544 | 544–592 | 592–656 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Hits regions | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| SF10 lineitem | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Q2 count | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Q8 grouped count | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| URL nonempty | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Title nonempty | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Model nonempty | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Q37 URL ranking | 8.0 | 10.98 | 1.35 | 0.00 | 0.52 | 4.27 | 4.11 | 0.20 | 0.03 | 0.50 |
| Q38 Title ranking | 8.0 | 11.71 | 1.35 | 0.00 | 4.84 | 1.60 | 3.16 | 0.23 | 0.03 | 0.50 |
| Q5 distinct users | 8.0 | 89.05 | 64.00 | 0.00 | 9.11 | 7.90 | 8.04 | 0.00 | 0.00 | 0.00 |
| Q6 distinct phrases | 8.0 | 19.31 | 0.00 | 0.00 | 1.46 | 8.34 | 8.19 | 1.29 | 0.03 | 0.00 |
| Q13 phrase ranking | 8.0 | 19.55 | 0.00 | 0.00 | 0.66 | 8.35 | 8.19 | 1.30 | 0.06 | 1.00 |
| Q21 URL contains | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Q9 distinct users by region | 8.0 | 295.69 | 128.00 | 0.50 | 42.74 | 7.68 | 8.04 | 0.00 | 86.60 | 22.13 |
| Q11 distinct users by model | 8.0 | 91.72 | 8.00 | 0.50 | 44.90 | 7.70 | 8.04 | 0.03 | 0.09 | 22.45 |
| Q14 distinct users by phrase | 8.0 | 141.03 | 64.00 | 0.50 | 36.80 | 8.33 | 8.19 | 1.29 | 0.09 | 21.81 |
| Q15 engine and phrase ranking | 8.0 | 85.26 | 0.00 | 0.00 | 44.83 | 8.34 | 8.19 | 1.29 | 0.19 | 22.42 |
| Users by OS | 8.0 | 53.85 | 7.00 | 0.50 | 24.38 | 3.50 | 5.87 | 0.00 | 0.41 | 12.19 |
| Users by agent | 8.0 | 55.04 | 8.00 | 0.50 | 24.45 | 3.59 | 5.93 | 0.00 | 0.36 | 12.22 |
| Users by language | 8.0 | 62.54 | 16.00 | 0.50 | 24.35 | 3.49 | 5.90 | 0.03 | 0.09 | 12.18 |
| Users by campaign source | 8.0 | 46.81 | 0.75 | 0.50 | 24.16 | 3.46 | 5.73 | 0.03 | 0.09 | 12.08 |
| Top titles by users | 8.0 | 85.96 | 32.00 | 0.50 | 22.75 | 9.35 | 8.43 | 0.73 | 0.09 | 12.10 |
| Country and OS | 8.0 | 38.02 | 0.00 | 0.00 | 24.20 | 1.48 | 0.03 | 0.03 | 0.19 | 12.10 |
| Minor version and OS | 8.0 | 38.26 | 0.00 | 0.00 | 24.38 | 1.43 | 0.03 | 0.03 | 0.19 | 12.19 |
| Original URL and search engine | 8.0 | 56.52 | 0.00 | 0.00 | 23.38 | 11.16 | 9.54 | 0.55 | 0.19 | 11.69 |
| Distinct original URLs | 8.0 | 21.79 | 0.00 | 0.00 | 0.64 | 11.12 | 9.44 | 0.55 | 0.03 | 0.00 |
| Distinct titles | 8.0 | 19.38 | 0.00 | 0.00 | 0.84 | 9.35 | 8.43 | 0.73 | 0.03 | 0.00 |
| Distinct campaigns | 8.0 | 0.52 | 0.00 | 0.00 | 0.06 | 0.30 | 0.10 | 0.03 | 0.03 | 0.00 |
| Distinct client addresses | 8.0 | 16.90 | 4.00 | 0.00 | 6.35 | 3.64 | 2.91 | 0.00 | 0.00 | 0.00 |
| Referer contains www. | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Original URL starts with https:// | 0.0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Potential reuse between consecutive requests

Each candidate keeps the first N MiB at each listed offset for up to eight private workers. The resident total includes every query once. Coverage counts all resident pages in those ranges. Possible overlap uses the lesser of the two resident counts in each MiB for the same allocation ordinal across neighboring queries. This upper bound assumes those pages coincide. The first request starts fresh. The totals have no wraparound from last to first. They do not establish that any retained byte can safely be reused.

| Workload | Offsets in MiB | N | Budget MiB | Resident MiB | Covered MiB | Possible overlap MiB | Fraction |
|---|---|---:|---:|---:|---:|---:|---:|
| Expanded 18 | 160 | 1 | 8 | 764.31 | 60.75 | 41.50 | 5.4% |
| Expanded 18 | 160 | 4 | 32 | 764.31 | 62.52 | 42.23 | 5.5% |
| Expanded 18 | 160 | 8 | 64 | 764.31 | 62.52 | 42.23 | 5.5% |
| Expanded 18 | 32, 160, 288 | 1 | 24 | 764.31 | 161.11 | 111.72 | 14.6% |
| Expanded 18 | 32, 160, 288 | 4 | 96 | 764.31 | 261.85 | 184.75 | 24.2% |
| Expanded 18 | 32, 160, 288 | 8 | 192 | 764.31 | 303.22 | 204.47 | 26.8% |
| Expanded 18 | 32, 160, 288, 416, 592 | 1 | 40 | 764.31 | 200.74 | 138.62 | 18.1% |
| Expanded 18 | 32, 160, 288, 416, 592 | 4 | 160 | 764.31 | 358.30 | 251.68 | 32.9% |
| Expanded 18 | 32, 160, 288, 416, 592 | 8 | 320 | 764.31 | 399.67 | 271.40 | 35.5% |
| Expanded 18 | 0, 16, 32, 160, 288, 416, 592 | 1 | 56 | 764.31 | 236.94 | 157.63 | 20.6% |
| Expanded 18 | 0, 16, 32, 160, 288, 416, 592 | 4 | 224 | 764.31 | 466.49 | 270.68 | 35.4% |
| Expanded 18 | 0, 16, 32, 160, 288, 416, 592 | 8 | 448 | 764.31 | 603.86 | 290.40 | 38.0% |
| Other 14 | 160 | 1 | 8 | 495.58 | 52.89 | 33.88 | 6.8% |
| Other 14 | 160 | 4 | 32 | 495.58 | 61.88 | 37.81 | 7.6% |
| Other 14 | 160 | 8 | 64 | 495.58 | 61.88 | 37.81 | 7.6% |
| Other 14 | 32, 160, 288 | 1 | 24 | 495.58 | 176.33 | 127.93 | 25.8% |
| Other 14 | 32, 160, 288 | 4 | 96 | 495.58 | 310.23 | 225.01 | 45.4% |
| Other 14 | 32, 160, 288 | 8 | 192 | 495.58 | 317.23 | 226.01 | 45.6% |
| Other 14 | 32, 160, 288, 416, 592 | 1 | 40 | 495.58 | 242.91 | 184.96 | 37.3% |
| Other 14 | 32, 160, 288, 416, 592 | 4 | 160 | 495.58 | 409.71 | 300.58 | 60.7% |
| Other 14 | 32, 160, 288, 416, 592 | 8 | 320 | 495.58 | 416.71 | 301.58 | 60.9% |
| Other 14 | 0, 16, 32, 160, 288, 416, 592 | 1 | 56 | 495.58 | 281.16 | 203.46 | 41.1% |
| Other 14 | 0, 16, 32, 160, 288, 416, 592 | 4 | 224 | 495.58 | 479.96 | 319.08 | 64.4% |
| Other 14 | 0, 16, 32, 160, 288, 416, 592 | 8 | 448 | 495.58 | 486.96 | 320.08 | 64.6% |
