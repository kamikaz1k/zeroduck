
## 1 million rows, 1 thread(s)

| Filter | Original ms | Native ms | Narrow Snappy ms | Narrow raw ms | Original / native | Reads to repay load |
|---|---:|---:|---:|---:|---:|---:|
| url_empty | 18.45 | 17.90 | 19.63 | 9.07 | 1.03× | 1528 |
| url_nonempty | 29.27 | 20.99 | 22.01 | 10.52 | 1.39× | 113 |
| title_empty | 32.22 | 13.11 | 14.48 | 5.70 | 2.44× | 49 |
| title_nonempty | 39.02 | 15.00 | 16.44 | 7.39 | 2.61× | 39 |
| model | 3.50 | 2.21 | 2.96 | 2.60 | 1.58× | 713 |
| source | 2.60 | 1.91 | 2.05 | 1.72 | 1.36× | 1331 |
| phrase | 6.23 | 3.53 | 5.42 | 3.87 | 1.75× | 348 |
| prefix | 57.70 | 50.61 | 50.88 | 38.79 | 1.13× | 142 |
| membership | 5.57 | 4.39 | 4.27 | 3.87 | 1.28× | 786 |
| contains | 97.32 | 89.73 | 92.45 | 79.85 | 1.09× | 111 |

## 8 million rows, 8 thread(s)

| Filter | Original ms | Native ms | Narrow Snappy ms | Narrow raw ms | Original / native | Reads to repay load |
|---|---:|---:|---:|---:|---:|---:|
| url_empty | 24.94 | 14.28 | 19.58 | 15.35 | 1.78× | 374 |
| url_nonempty | 48.12 | 29.13 | 44.10 | 42.18 | 1.60× | 218 |
| title_empty | 67.55 | 31.18 | 53.62 | 38.27 | 2.19× | 101 |
| title_nonempty | 83.63 | 39.38 | 66.12 | 46.74 | 2.14× | 85 |
| model | 8.03 | 3.90 | 6.38 | 6.10 | 2.11× | 901 |
| source | 3.30 | 2.28 | 2.08 | 2.00 | 1.40× | 4065 |
| phrase | 22.86 | 10.00 | 16.69 | 12.05 | 2.27× | 299 |
| prefix | 104.86 | 79.61 | 95.49 | 86.35 | 1.28× | 174 |
| membership | 15.27 | 10.15 | 13.86 | 13.23 | 1.51× | 781 |
| contains | 156.21 | 122.83 | 141.12 | 131.77 | 1.28× | 109 |
