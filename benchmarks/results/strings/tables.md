# String reader measurements

## Original v14 samples

| Filter | Samples | Snappy tag and copy loops | String classifier |
|---|---:|---:|---:|
| URL-eq | 808 | 742 (91.8%) | 18 (2.2%) |
| URL-ne | 791 | 725 (91.7%) | 16 (2.0%) |
| Title-eq | 890 | 819 (92.0%) | 27 (3.0%) |
| Title-ne | 891 | 811 (91.0%) | 26 (2.9%) |
| SearchPhrase-eq | 80 | 20 (25.0%) | 3 (3.8%) |
| SearchPhrase-ne | 76 | 23 (30.3%) | 2 (2.6%) |

## 1 million rows

Original uses v14 for comparisons and the first scalar implementation for the new operators. [First](final-byte1.csv) · [Repeat](repeat-byte1.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 66.17 | 52.93 | 52.00 | 1.27× | 1.00× | 14/14 |
| URL-present | 66.23 | 52.55 | 76.00 | 1.26× | 1.43× | 14/14 |
| Title-empty | 74.92 | 63.38 | 92.00 | 1.19× | 1.46× | 14/14 |
| Title-present | 74.79 | 63.62 | 104.00 | 1.17× | 1.65× | 14/14 |
| prefix | 69.55 | 54.50 | 106.50 | 1.26× | 1.95× | 14/14 |
| membership | 5.09 | 4.92 | 9.00 | 1.04× | 1.79× | 13/14 |
| substring | 124.92 | 98.38 | 147.00 | 1.27× | 1.51× | 14/14 |
| URL-none | 46.35 | 45.83 | 74.50 | 1.00× | 1.62× | 7/14 |
| Title-none | 64.78 | 64.26 | 139.50 | 1.01× | 2.16× | 9/14 |
| URL-snappy | 66.99 | 53.70 | 71.00 | 1.25× | 1.32× | 14/14 |
| Title-snappy | 76.41 | 64.96 | 105.00 | 1.17× | 1.63× | 13/14 |

## 8 million rows

Original uses v14 for comparisons and the first scalar implementation for the new operators. [First](final-byte8.csv) · [Repeat](repeat-byte8.csv)

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 115.70 | 98.55 | 76.00 | 1.18× | 0.76× | 14/14 |
| URL-present | 118.32 | 101.06 | 152.50 | 1.16× | 1.55× | 12/14 |
| Title-empty | 208.05 | 181.12 | 214.00 | 1.17× | 1.20× | 12/14 |
| Title-present | 201.50 | 179.06 | 235.00 | 1.13× | 1.32× | 11/14 |
| prefix | 120.51 | 103.15 | 197.50 | 1.17× | 1.89× | 12/14 |
| membership | 14.92 | 12.26 | 23.00 | 1.06× | 1.98× | 10/14 |
| substring | 188.43 | 150.32 | 246.00 | 1.23× | 1.64× | 13/14 |

## DuckDB binary_as_string=true on eight million rows

| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |
|---|---:|---:|---:|---:|---:|---:|
| URL-empty | 115.59 | 97.86 | 92.00 | 1.18× | 0.94× | 7/7 |
| prefix | 119.95 | 102.38 | 191.00 | 1.21× | 1.87× | 7/7 |
| membership | 10.61 | 10.19 | 22.00 | 1.02× | 2.16× | 5/7 |
| substring | 181.93 | 150.48 | 235.00 | 1.16× | 1.57× | 6/7 |
