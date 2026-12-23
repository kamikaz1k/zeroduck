# Withholding one observation per bucket for exact top K

This offline model compares memory traffic and necessary page replays. It supplies no timings. All ten rankings agree with DuckDB 2.0.1. Original URL and search engine on shards 92–99 also matches the stored [Apple guest answer](alternate47.log). The samples overlap.

Each eligible PLAIN string maps to one bucket using a CRC32 of the full key. Withhold the first matching row per bucket and count every other row by exact string and measure. Each group is missing at most one count. If the observed tenth count L exceeds one, a group that could finish in the top ten has at least L − 1 observed rows. Read every such group’s bucket if occupied. Restore the exact row, even on a collision, then rank again. If L is one or less, replay all withheld rows. All ties at the threshold are checked, including groups beyond the first ten.

The arena estimate counts one padded record per distinct byte key. Net subtracts the cost of touched 4 KiB pages in a four-byte locator array from the bytes saved by skipping unreplayed singletons. It charges a full record for each replayed singleton. The locator assumes a stable ordinal within a 32-bit row limit. This ignores synchronization, finding page boundaries, extra allocations, dictionary lookups and rank rescans. Replay counts each necessary data page and dependent dictionary once for both columns. Values are uncompressed MiB. The two values in each cell use forward and reversed row order. Actual worker order can differ.

[Raw measures](topk48.csv) · [Calculation](../../vm/topk_bounds.py) · [Tests](../../../tests/check_topk_bounds.py)

## Mixed · shards 0, 50, 92, 99

### OriginalURL and SearchEngineID

560,101 keys, 378,232 singletons, 571,444 groups, 311.35 MiB in records. Tenth count 398.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 225,855 | 398 / 397 | 10 / 10 | 16 / 15 | 8.74 / 10.11 | 72.39 / 78.41 |
| 32 | 2^21 | 458,158 | 398 / 397 | 10 / 10 | 14 / 15 | 7.05 / 7.26 | 148.40 / 149.99 |
| 32 | 2^24 | 508,816 | 397 / 397 | 10 / 10 | 14 / 12 | 6.93 / 5.87 | 110.66 / 110.82 |
| 128 | 2^18 | 217,696 | 398 / 398 | 1 / 1 | 3 / 3 | 1.17 / 1.17 | 76.60 / 82.29 |
| 128 | 2^21 | 416,331 | 398 / 398 | 1 / 1 | 3 / 3 | 1.17 / 1.17 | 146.63 / 148.04 |
| 128 | 2^24 | 457,537 | 398 / 398 | 1 / 1 | 3 / 3 | 1.17 / 1.17 | 106.76 / 106.90 |

### SearchPhrase and SearchEngineID

280,970 keys, 214,577 singletons, 293,242 groups, 23.46 MiB in records. Tenth count 660.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 106,726 | 660 / 660 | 2 / 2 | 4 / 6 | 2.06 / 2.40 | 6.63 / 6.65 |
| 32 | 2^21 | 132,686 | 660 / 660 | 1 / 1 | 3 / 3 | 1.05 / 1.05 | 1.52 / 1.53 |
| 32 | 2^24 | 136,454 | 660 / 660 | 1 / 1 | 3 / 3 | 1.05 / 1.05 | -54.19 / -54.19 |
| 128 | 2^18 | 6,440 | 660 / 660 | 1 / 1 | 3 / 3 | 1.05 / 1.05 | -0.12 / -0.12 |
| 128 | 2^21 | 6,494 | 660 / 660 | 1 / 1 | 3 / 3 | 1.05 / 1.05 | -6.73 / -6.73 |
| 128 | 2^24 | 6,500 | 660 / 660 | 1 / 1 | 3 / 3 | 1.05 / 1.05 | -20.07 / -20.07 |

### SearchPhrase alone

280,970 keys, 214,577 singletons, 280,970 groups, 23.46 MiB in records. Tenth count 991.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 106,726 | 991 / 991 | 3 / 3 | 3 / 3 | 2.36 / 2.53 | 6.63 / 6.65 |
| 32 | 2^21 | 132,686 | 991 / 991 | 2 / 2 | 2 / 2 | 1.85 / 1.85 | 1.52 / 1.53 |
| 32 | 2^24 | 136,454 | 991 / 991 | 2 / 2 | 2 / 2 | 1.85 / 1.85 | -54.19 / -54.19 |
| 128 | 2^18 | 6,440 | 991 / 991 | 1 / 1 | 1 / 1 | 0.84 / 0.84 | -0.12 / -0.12 |
| 128 | 2^21 | 6,494 | 991 / 991 | 1 / 1 | 1 / 1 | 0.84 / 0.84 | -6.73 / -6.73 |
| 128 | 2^24 | 6,500 | 991 / 991 | 1 / 1 | 1 / 1 | 0.84 / 0.84 | -20.07 / -20.07 |

### Title and OS

545,066 keys, 324,829 singletons, 736,725 groups, 81.94 MiB in records. Tenth count 15,983.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 217,784 | 15,983 / 15,983 | 5 / 5 | 11 / 11 | 5.85 / 5.62 | 14.60 / 18.44 |
| 32 | 2^21 | 417,716 | 15,983 / 15,983 | 5 / 5 | 10 / 13 | 4.52 / 5.83 | 26.75 / 27.73 |
| 32 | 2^24 | 459,636 | 15,983 / 15,983 | 5 / 5 | 10 / 15 | 4.52 / 5.00 | -25.14 / -25.02 |
| 128 | 2^18 | 135,628 | 15,983 / 15,983 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 13.00 / 15.55 |
| 128 | 2^21 | 182,588 | 15,983 / 15,983 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 12.52 / 12.97 |
| 128 | 2^24 | 190,036 | 15,983 / 15,983 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | -42.42 / -42.36 |

### BrowserCountry and OS

68 keys, 1 singletons, 744 groups, 0.00 MiB in records. Tenth count 46,747.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 32 | 2^21 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 32 | 2^24 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^18 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^21 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^24 | 0 | 46,747 / 46,747 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |

## Last eight · shards 92, 93, 94, 95, 96, 97, 98, 99

### OriginalURL and SearchEngineID

857,328 keys, 638,404 singletons, 893,725 groups, 339.22 MiB in records. Tenth count 1,111.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 245,873 | 1,110 / 1,111 | 9 / 9 | 19 / 20 | 10.68 / 8.77 | 69.90 / 73.70 |
| 32 | 2^21 | 618,454 | 1,110 / 1,110 | 9 / 9 | 21 / 18 | 8.20 / 6.46 | 178.90 / 179.82 |
| 32 | 2^24 | 716,806 | 1,110 / 1,110 | 9 / 9 | 18 / 18 | 6.91 / 6.35 | 153.76 / 153.92 |
| 128 | 2^18 | 237,929 | 1,111 / 1,111 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 76.76 / 80.23 |
| 128 | 2^21 | 542,067 | 1,111 / 1,111 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 176.47 / 177.24 |
| 128 | 2^24 | 615,242 | 1,111 / 1,111 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 146.25 / 146.39 |

### SearchPhrase and SearchEngineID

616,303 keys, 495,108 singletons, 645,257 groups, 51.26 MiB in records. Tenth count 1,198.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 167,840 | 1,198 / 1,198 | 1 / 1 | 3 / 3 | 1.16 / 1.13 | 10.64 / 10.74 |
| 32 | 2^21 | 251,764 | 1,198 / 1,198 | 1 / 1 | 3 / 3 | 1.16 / 1.13 | 9.74 / 9.75 |
| 32 | 2^24 | 265,987 | 1,198 / 1,198 | 1 / 1 | 3 / 3 | 1.16 / 1.13 | -45.23 / -45.23 |
| 128 | 2^18 | 13,059 | 1,198 / 1,198 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.83 / 0.83 |
| 128 | 2^21 | 13,329 | 1,198 / 1,198 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | -6.12 / -6.12 |
| 128 | 2^24 | 13,357 | 1,198 / 1,198 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | -33.75 / -33.75 |

### SearchPhrase alone

616,303 keys, 495,108 singletons, 616,303 groups, 51.26 MiB in records. Tenth count 1,420.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 167,840 | 1,420 / 1,420 | 1 / 1 | 1 / 1 | 1.03 / 0.97 | 10.64 / 10.74 |
| 32 | 2^21 | 251,764 | 1,420 / 1,420 | 1 / 1 | 1 / 1 | 1.03 / 0.97 | 9.74 / 9.75 |
| 32 | 2^24 | 265,987 | 1,420 / 1,420 | 1 / 1 | 1 / 1 | 1.03 / 0.97 | -45.23 / -45.23 |
| 128 | 2^18 | 13,059 | 1,420 / 1,420 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.83 / 0.83 |
| 128 | 2^21 | 13,329 | 1,420 / 1,420 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | -6.12 / -6.12 |
| 128 | 2^24 | 13,357 | 1,420 / 1,420 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | -33.75 / -33.75 |

### Title and OS

1,206,610 keys, 794,166 singletons, 1,616,754 groups, 179.57 MiB in records. Tenth count 27,317.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 256,961 | 27,317 / 27,317 | 5 / 5 | 11 / 11 | 5.52 / 5.64 | 21.75 / 20.68 |
| 32 | 2^21 | 813,393 | 27,317 / 27,316 | 5 / 5 | 13 / 13 | 5.67 / 3.83 | 71.71 / 71.16 |
| 32 | 2^24 | 998,165 | 27,316 / 27,316 | 5 / 5 | 13 / 13 | 5.69 / 3.83 | 35.06 / 34.95 |
| 128 | 2^18 | 207,878 | 27,317 / 27,317 | 2 / 2 | 6 / 6 | 2.19 / 2.34 | 28.70 / 27.85 |
| 128 | 2^21 | 375,171 | 27,317 / 27,317 | 2 / 2 | 6 / 6 | 2.37 / 1.30 | 47.26 / 47.06 |
| 128 | 2^24 | 408,468 | 27,317 / 27,317 | 2 / 2 | 6 / 6 | 2.42 / 1.30 | -3.61 / -3.65 |

### BrowserCountry and OS

80 keys, 7 singletons, 968 groups, 0.00 MiB in records. Tenth count 84,223.

| Minimum bytes | Buckets | Withheld | Lower cutoff | Replayed rows | Pages | Replay MiB | Net MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 2^18 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 32 | 2^21 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 32 | 2^24 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^18 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^21 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |
| 128 | 2^24 | 0 | 84,223 / 84,223 | 0 / 0 | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 |

