## Temporary first measures in byte groups

Averages over three runs with separate counters for each worker. Every result matched DuckDB. The loop has already excluded NULLs and equal adjacent pairs. The producer can install the first measure, match that measure, write a 16-byte pair, or use the shared fallback. The saved volume is the logical payload of the first two paths. The diagnostic binary is excluded from timings.

| Case | Entered | Installed | Matched | Logged | Fallback | Kept out of log | Payload saved, MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| degree-single | 1,048,631 | 131,072 | 917,504 | 55 | 0 | 99.99% | 16.00 |
| degree-paired | 1,048,631 | 131,072 | 393,216 | 524,343 | 0 | 50.00% | 8.00 |
| degree-unique | 1,048,631 | 131,072 | 0 | 917,559 | 0 | 12.50% | 2.00 |
| degree-common | 1,048,631 | 256 | 0 | 1,048,375 | 0 | 0.02% | 0.00 |
| distinct-one | 1,034,344 | 256,013 | 70 | 778,261 | 0 | 24.76% | 3.91 |
| distinct-sparse | 28,520 | 10,490 | 70 | 17,960 | 0 | 37.03% | 0.16 |
| distinct-hot | 1,034,344 | 244 | 70 | 1,034,030 | 0 | 0.03% | 0.00 |
| distinct-wide | 1,034,344 | 38 | 7 | 1,034,299 | 0 | 0.00% | 0.00 |
| report-Q11-8 | 68,918 | 85 | 3 | 68,830 | 0 | 0.13% | 0.00 |
| report-Q14-8 | 927,824 | 725,147 | 8,635 | 194,042 | 0 | 79.09% | 11.20 |
| report-Q11-100 | 1,429,407 | 165 | 42 | 1,429,200 | 0 | 0.01% | 0.00 |
| report-Q14-100 | 10,947,996 | 6,019,102 | 124,321 | 4,804,573 | 0 | 56.11% | 93.74 |

[Per-worker counts](first48-counts.csv) · [Result and reader hashes](first48-counts.err)
