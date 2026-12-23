# String scan and grouping trials

Times are warm median milliseconds. Ratios are the medians of within-round ratios. Values above 1 favor the trial. Each block excludes its own round zero. Only the first two tables use the selected v32 decoder.

## Apple local, both orders

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 26.69 | 26.55 | 30.13 | 1.01 | 1.13 | 10/18 |
| regions | 7.99 | 7.64 | 9.30 | 0.96 | 1.22 | 7/18 |
| lineitem | 117.17 | 111.02 | 130.79 | 1.00 | 1.12 | 10/18 |
| Title | 134.13 | 99.80 | 107.67 | 1.39 | 0.98 | 16/18 |
| URL | 56.71 | 50.18 | 48.72 | 1.13 | 0.97 | 17/18 |
| MobilePhoneModel | 3.46 | 3.64 | 4.98 | 0.96 | 1.42 | 8/18 |
| original37 | 96.54 | 91.82 | 57.58 | 1.06 | 0.64 | 17/18 |
| original38 | 53.63 | 52.73 | 38.13 | 1.03 | 0.71 | 14/18 |
| Q37 | 97.98 | 96.94 | 54.11 | 1.00 | 0.55 | 9/18 |
| Q38 | 55.04 | 53.91 | 33.19 | 1.03 | 0.62 | 11/18 |
| URL-dense-SNAPPY-count | 36.43 | 32.73 | 33.50 | 1.11 | 1.01 | 13/18 |
| Title-dense-SNAPPY-count | 53.11 | 43.67 | 42.84 | 1.26 | 1.00 | 16/18 |
| many-dense-SNAPPY-count | 15.61 | 13.74 | 17.44 | 1.12 | 1.31 | 15/18 |
| spread-dense-SNAPPY-count | 11.02 | 11.32 | 13.93 | 0.95 | 1.20 | 4/18 |
| URL-sparse-SNAPPY-count | 31.82 | 28.94 | 29.35 | 1.15 | 0.98 | 18/18 |
| Title-sparse-SNAPPY-count | 54.78 | 42.78 | 42.75 | 1.29 | 0.98 | 18/18 |
| URL-dense-SNAPPY-group | 182.08 | 182.53 | 98.66 | 1.02 | 0.53 | 10/18 |
| Title-dense-SNAPPY-group | 167.43 | 145.07 | 98.24 | 1.01 | 0.62 | 9/18 |

## Docker local except host-mounted originals

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 42.57 | 43.11 | 48.39 | 0.97 | 1.07 | 3/9 |
| regions | 10.16 | 10.08 | 12.76 | 0.97 | 1.21 | 4/9 |
| lineitem | 144.65 | 142.18 | 229.73 | 1.03 | 1.68 | 6/9 |
| Title | 126.99 | 93.52 | 173.80 | 1.32 | 1.75 | 9/9 |
| URL | 59.95 | 52.03 | 100.55 | 1.17 | 1.96 | 9/9 |
| MobilePhoneModel | 3.42 | 3.52 | 5.48 | 0.96 | 1.75 | 4/9 |
| original37 | 111.59 | 121.33 | 122.95 | 0.95 | 0.98 | 3/9 |
| original38 | 61.99 | 61.34 | 64.02 | 1.01 | 1.04 | 5/9 |
| Q37 | 119.01 | 114.62 | 83.23 | 1.05 | 0.76 | 7/9 |
| Q38 | 57.15 | 55.86 | 44.39 | 1.03 | 0.81 | 6/9 |
| URL-dense-SNAPPY-count | 48.25 | 36.32 | 70.30 | 1.19 | 1.89 | 9/9 |
| Title-dense-SNAPPY-count | 59.90 | 54.09 | 106.66 | 1.14 | 1.90 | 8/9 |
| many-dense-SNAPPY-count | 14.57 | 14.06 | 23.74 | 1.07 | 1.71 | 7/9 |
| spread-dense-SNAPPY-count | 12.21 | 12.97 | 22.48 | 0.95 | 1.67 | 4/9 |
| URL-sparse-SNAPPY-count | 35.98 | 36.76 | 55.01 | 1.05 | 1.66 | 5/9 |
| Title-sparse-SNAPPY-count | 59.39 | 51.70 | 106.15 | 1.22 | 2.14 | 9/9 |
| URL-dense-SNAPPY-group | 222.07 | 218.68 | 145.00 | 1.20 | 0.68 | 6/9 |
| Title-dense-SNAPPY-group | 189.43 | 193.51 | 157.66 | 0.98 | 0.81 | 4/9 |

## tail · key-tail

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 101.34 | 107.78 | 61.80 | 0.94 | 0.54 | 1/6 |
| original38 | 53.83 | 56.39 | 37.08 | 0.95 | 0.68 | 2/6 |
| Q37 | 92.13 | 93.74 | 52.96 | 1.00 | 0.57 | 3/6 |
| Q38 | 47.47 | 47.79 | 28.41 | 0.98 | 0.60 | 2/6 |
| many-dense-NONE-group | 98.32 | 95.69 | 41.09 | 1.13 | 0.45 | 4/6 |
| many-dense-SNAPPY-group | 117.37 | 85.73 | 43.86 | 1.10 | 0.47 | 5/6 |
| many-sparse-NONE-group | 32.63 | 40.05 | 19.27 | 0.85 | 0.46 | 0/6 |
| many-sparse-SNAPPY-group | 30.08 | 34.59 | 16.66 | 0.88 | 0.48 | 0/6 |
| spread-dense-NONE-group | 14.23 | 16.80 | 19.20 | 0.85 | 1.17 | 1/6 |
| spread-dense-SNAPPY-group | 19.17 | 25.86 | 21.51 | 0.77 | 0.86 | 0/6 |
| spread-sparse-NONE-group | 5.89 | 6.99 | 11.93 | 0.84 | 1.66 | 1/6 |
| spread-sparse-SNAPPY-group | 8.96 | 12.46 | 13.45 | 0.73 | 1.10 | 0/6 |
| URL-dense-NONE-group | 197.39 | 192.43 | 102.58 | 1.12 | 0.50 | 4/6 |
| URL-dense-SNAPPY-group | 289.07 | 203.01 | 99.93 | 1.51 | 0.49 | 5/6 |
| URL-sparse-NONE-group | 43.85 | 46.06 | 39.37 | 0.93 | 0.79 | 2/6 |
| URL-sparse-SNAPPY-group | 61.42 | 63.48 | 36.73 | 0.97 | 0.58 | 3/6 |
| Title-dense-NONE-group | 109.16 | 104.73 | 91.13 | 1.05 | 0.84 | 4/6 |
| Title-dense-SNAPPY-group | 174.05 | 150.10 | 93.59 | 1.15 | 0.63 | 4/6 |
| Title-sparse-NONE-group | 61.20 | 55.49 | 71.62 | 1.03 | 1.27 | 4/6 |
| Title-sparse-SNAPPY-group | 72.75 | 77.70 | 50.87 | 0.94 | 0.65 | 0/6 |

## lookup · key-equal

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 93.59 | 91.44 | 53.78 | 1.02 | 0.58 | 5/8 |
| original38 | 51.10 | 52.12 | 35.11 | 0.99 | 0.67 | 4/8 |
| many-dense-NONE-group | 127.51 | 117.52 | 53.62 | 1.25 | 0.48 | 5/8 |
| many-sparse-NONE-group | 40.91 | 37.70 | 20.03 | 1.13 | 0.55 | 5/8 |
| spread-dense-NONE-group | 13.61 | 17.40 | 22.47 | 0.97 | 1.26 | 2/8 |
| spread-sparse-NONE-group | 7.79 | 7.31 | 14.85 | 1.08 | 1.98 | 4/8 |
| URL-dense-NONE-group | 123.36 | 125.15 | 78.73 | 0.97 | 0.63 | 3/8 |
| Title-dense-NONE-group | 104.84 | 113.64 | 122.80 | 0.99 | 0.86 | 4/8 |
| URL-sparse-SNAPPY-group | 58.16 | 57.73 | 34.16 | 0.98 | 0.56 | 4/8 |
| Title-sparse-SNAPPY-group | 67.23 | 68.25 | 43.97 | 0.99 | 0.64 | 2/8 |

## lookup · key-populate

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 93.59 | 87.52 | 53.78 | 1.05 | 0.63 | 7/8 |
| original38 | 51.10 | 47.05 | 35.11 | 1.12 | 0.75 | 8/8 |
| many-dense-NONE-group | 127.51 | 146.07 | 53.62 | 1.09 | 0.39 | 7/8 |
| many-sparse-NONE-group | 40.91 | 32.59 | 20.03 | 1.29 | 0.64 | 7/8 |
| spread-dense-NONE-group | 13.61 | 25.97 | 22.47 | 0.64 | 0.84 | 0/8 |
| spread-sparse-NONE-group | 7.79 | 16.76 | 14.85 | 0.47 | 0.92 | 0/8 |
| URL-dense-NONE-group | 123.36 | 116.72 | 78.73 | 1.08 | 0.67 | 7/8 |
| Title-dense-NONE-group | 104.84 | 97.29 | 122.80 | 1.07 | 1.07 | 6/8 |
| URL-sparse-SNAPPY-group | 58.16 | 51.07 | 34.16 | 1.12 | 0.66 | 8/8 |
| Title-sparse-SNAPPY-group | 67.23 | 64.10 | 43.97 | 1.07 | 0.69 | 7/8 |

## tags · snappy-tags

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 101.92 | 111.97 | 61.19 | 0.98 | 0.58 | 2/6 |
| original38 | 52.70 | 50.84 | 35.44 | 1.06 | 0.73 | 4/6 |
| URL-dense-SNAPPY-count | 31.62 | 27.41 | 26.90 | 1.17 | 0.91 | 6/6 |
| Title-dense-SNAPPY-count | 49.96 | 42.57 | 39.57 | 1.18 | 0.93 | 6/6 |
| taxi | 24.77 | 25.10 | 27.30 | 0.99 | 1.09 | 1/6 |
| many-dense-SNAPPY-count | 12.28 | 12.37 | 16.32 | 1.06 | 1.34 | 5/6 |
| spread-dense-SNAPPY-count | 7.28 | 7.80 | 13.22 | 0.93 | 1.66 | 1/6 |
| URL-sparse-SNAPPY-count | 29.39 | 26.64 | 27.02 | 1.10 | 1.01 | 6/6 |
| Title-sparse-SNAPPY-count | 52.75 | 43.65 | 42.21 | 1.21 | 0.96 | 6/6 |
| URL-dense-SNAPPY-group | 141.25 | 140.19 | 73.08 | 1.00 | 0.51 | 3/6 |
| Title-dense-SNAPPY-group | 150.81 | 154.04 | 99.23 | 1.03 | 0.60 | 4/6 |

## docker-tags · snappy-tags

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 157.93 | 174.64 | 190.67 | 1.01 | 1.08 | 3/6 |
| original38 | 71.20 | 65.48 | 68.65 | 1.13 | 1.01 | 4/6 |
| URL-dense-SNAPPY-count | 42.47 | 43.02 | 81.60 | 0.99 | 1.85 | 3/6 |
| Title-dense-SNAPPY-count | 58.92 | 47.42 | 94.50 | 1.19 | 1.95 | 5/6 |
| taxi | 44.25 | 45.20 | 53.89 | 0.98 | 1.19 | 3/6 |
| many-dense-SNAPPY-count | 15.88 | 17.61 | 29.30 | 1.00 | 1.69 | 3/6 |
| spread-dense-SNAPPY-count | 11.26 | 12.80 | 19.44 | 0.91 | 1.59 | 0/6 |
| URL-sparse-SNAPPY-count | 39.38 | 42.07 | 66.56 | 1.00 | 1.58 | 3/6 |
| Title-sparse-SNAPPY-count | 62.60 | 51.73 | 106.09 | 1.14 | 1.92 | 4/6 |
| URL-dense-SNAPPY-group | 217.34 | 205.02 | 132.72 | 1.00 | 0.64 | 3/6 |
| Title-dense-SNAPPY-group | 210.07 | 185.44 | 168.89 | 1.06 | 0.99 | 4/6 |
| Q37 | 127.76 | 112.45 | 90.26 | 1.14 | 0.81 | 5/6 |
| Q38 | 54.20 | 52.25 | 42.67 | 1.02 | 0.79 | 3/6 |

## advance · snappy-tags

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 108.06 | 106.26 | 64.55 | 0.98 | 0.58 | 4/8 |
| original38 | 52.08 | 50.74 | 35.54 | 1.03 | 0.69 | 6/8 |
| URL-dense-SNAPPY-count | 31.01 | 27.57 | 27.22 | 1.12 | 0.98 | 6/8 |
| Title-dense-SNAPPY-count | 60.15 | 51.11 | 47.47 | 1.15 | 1.00 | 6/8 |
| taxi | 26.16 | 28.86 | 30.85 | 0.90 | 1.10 | 1/8 |
| many-dense-SNAPPY-count | 15.19 | 13.87 | 16.64 | 1.04 | 1.16 | 5/8 |
| spread-dense-SNAPPY-count | 10.82 | 11.47 | 14.29 | 0.94 | 1.23 | 2/8 |
| URL-sparse-SNAPPY-count | 32.01 | 30.78 | 29.42 | 1.05 | 0.95 | 5/8 |
| Title-sparse-SNAPPY-count | 51.90 | 43.19 | 39.11 | 1.20 | 0.89 | 8/8 |
| URL-dense-SNAPPY-group | 202.66 | 206.11 | 101.42 | 1.03 | 0.54 | 4/8 |
| Title-dense-SNAPPY-group | 159.23 | 145.43 | 95.24 | 1.10 | 0.65 | 8/8 |

## advance · snappy-advance

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| original37 | 108.06 | 94.42 | 64.55 | 1.15 | 0.63 | 6/8 |
| original38 | 52.08 | 51.20 | 35.54 | 1.03 | 0.68 | 5/8 |
| URL-dense-SNAPPY-count | 31.01 | 26.96 | 27.22 | 1.16 | 1.02 | 7/8 |
| Title-dense-SNAPPY-count | 60.15 | 44.40 | 47.47 | 1.25 | 0.96 | 6/8 |
| taxi | 26.16 | 29.52 | 30.85 | 0.90 | 1.12 | 0/8 |
| many-dense-SNAPPY-count | 15.19 | 13.61 | 16.64 | 1.14 | 1.30 | 6/8 |
| spread-dense-SNAPPY-count | 10.82 | 11.27 | 14.29 | 0.95 | 1.26 | 2/8 |
| URL-sparse-SNAPPY-count | 32.01 | 27.56 | 29.42 | 1.13 | 1.06 | 6/8 |
| Title-sparse-SNAPPY-count | 51.90 | 41.35 | 39.11 | 1.25 | 0.93 | 7/8 |
| URL-dense-SNAPPY-group | 202.66 | 171.94 | 101.42 | 1.09 | 0.63 | 4/8 |
| Title-dense-SNAPPY-group | 159.23 | 148.44 | 95.24 | 1.14 | 0.65 | 7/8 |

## docker-advance · snappy-advance

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| Title-dense-SNAPPY-group | 227.20 | 216.32 | 184.01 | 1.17 | 0.93 | 6/9 |
| URL-dense-SNAPPY-group | 240.97 | 251.23 | 151.29 | 0.86 | 0.62 | 3/9 |
| Title-sparse-SNAPPY-count | 61.60 | 53.48 | 105.91 | 1.24 | 2.21 | 9/9 |
| URL-sparse-SNAPPY-count | 34.11 | 29.91 | 57.65 | 1.11 | 1.92 | 9/9 |
| spread-dense-SNAPPY-count | 13.29 | 12.90 | 19.83 | 1.04 | 1.51 | 7/9 |
| many-dense-SNAPPY-count | 16.92 | 15.74 | 25.29 | 1.11 | 1.73 | 8/9 |
| taxi | 41.79 | 41.96 | 46.94 | 1.01 | 1.12 | 5/9 |
| Title-dense-SNAPPY-count | 70.03 | 49.63 | 103.58 | 1.27 | 1.99 | 9/9 |
| URL-dense-SNAPPY-count | 42.74 | 33.59 | 63.16 | 1.14 | 1.87 | 8/9 |
| original38 | 68.95 | 69.98 | 70.96 | 0.95 | 1.06 | 3/9 |
| original37 | 136.20 | 152.12 | 141.22 | 0.95 | 1.04 | 4/9 |
| Q37 | 110.67 | 106.32 | 86.20 | 1.01 | 0.80 | 6/9 |
| Q38 | 59.44 | 63.22 | 47.05 | 1.04 | 0.80 | 7/9 |

## apple-holdout · snappy-advance

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 27.48 | 34.48 | 33.86 | 0.96 | 1.03 | 4/9 |
| regions | 7.39 | 6.94 | 9.05 | 1.13 | 1.40 | 8/9 |
| lineitem | 110.90 | 124.85 | 143.97 | 0.95 | 1.00 | 2/9 |
| Title | 131.91 | 91.67 | 102.09 | 1.39 | 1.05 | 9/9 |
| URL | 60.09 | 53.36 | 49.98 | 1.19 | 0.93 | 7/9 |
| MobilePhoneModel | 2.67 | 2.70 | 3.86 | 0.97 | 1.41 | 3/9 |
| original37 | 99.07 | 150.02 | 68.55 | 0.82 | 0.38 | 2/9 |
| original38 | 57.01 | 57.09 | 41.80 | 1.03 | 0.78 | 5/9 |
| Q37 | 103.90 | 108.06 | 57.56 | 0.97 | 0.58 | 3/9 |
| Q38 | 53.63 | 52.63 | 33.40 | 1.06 | 0.66 | 7/9 |
| URL-dense-SNAPPY-count | 32.48 | 30.88 | 32.21 | 1.10 | 1.06 | 9/9 |
| Title-dense-SNAPPY-count | 59.53 | 47.49 | 53.11 | 1.27 | 1.14 | 9/9 |
| many-dense-SNAPPY-count | 18.02 | 14.95 | 17.93 | 1.08 | 1.19 | 7/9 |
| spread-dense-SNAPPY-count | 11.96 | 12.94 | 14.62 | 0.87 | 1.20 | 3/9 |

## control-holdout · snappy-advance

| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |
|---|---:|---:|---:|---:|---:|---:|
| taxi | 49.39 | 48.77 | 54.41 | 0.98 | 1.12 | 4/9 |
| regions | 10.86 | 11.06 | 14.92 | 0.99 | 1.28 | 3/9 |
| lineitem | 140.48 | 146.27 | 233.95 | 0.95 | 1.60 | 1/9 |
| Title | 139.87 | 103.03 | 203.91 | 1.36 | 1.84 | 9/9 |
| URL | 63.62 | 54.37 | 104.28 | 1.09 | 1.80 | 7/9 |
| MobilePhoneModel | 4.60 | 4.90 | 6.81 | 0.98 | 1.37 | 4/9 |
| original37 | 111.31 | 108.25 | 107.08 | 1.03 | 1.04 | 8/9 |
| original38 | 59.38 | 57.70 | 56.28 | 1.03 | 0.99 | 7/9 |
| Q37 | 107.57 | 104.31 | 110.47 | 1.02 | 0.84 | 6/9 |
| Q38 | 63.66 | 68.31 | 49.78 | 0.93 | 0.78 | 3/9 |
| URL-dense-SNAPPY-count | 44.58 | 40.13 | 77.65 | 1.11 | 1.95 | 8/9 |
| Title-dense-SNAPPY-count | 59.95 | 45.85 | 100.56 | 1.31 | 2.17 | 9/9 |
| many-dense-SNAPPY-count | 19.65 | 19.19 | 33.46 | 1.06 | 1.70 | 6/9 |
| spread-dense-SNAPPY-count | 12.85 | 13.25 | 21.70 | 0.99 | 1.64 | 4/9 |
