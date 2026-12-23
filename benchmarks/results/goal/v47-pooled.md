# v47 on the local Apple guest across 3 campaigns

Each campaign uses the same release queries, timing code, answers, reader, DuckDB and monotonic timer. Each input has one warmup per engine per direction, then an equal number of repetitions with alternating engines. Host load is the range of system-wide one-minute averages. All measured pairs count, including pressured periods. For the combined rows, first pool the raw pairs by query. Geometric uses each query’s median ratio, summed divides totals of independent medians, and gap is time above half the DuckDB sum. The two panels have separate measurements. These are repeated queries. No complete-pass rounds enter this report.

| Panel | Campaign | Pairs per query | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | At 2× | Host load |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Core 14 | [Run 1](v47-direct.md) | 20 | 3.002× | 2.507× | 1,804.42 | 4,524.54 | -457.85 | 11/14 | 73.8–106.0 |
| Core 14 | [Run 2](v47-repeat-direct.md) | 20 | 2.844× | 1.682× | 3,165.69 | 5,324.98 | +503.19 | 9/14 | 69.0–350.3 |
| Core 14 | [Run 3](v47-third-direct.md) | 20 | 3.034× | 2.483× | 1,252.57 | 3,109.65 | -302.26 | 11/14 | 13.9–17.9 |
| Core 14 | [All runs](v47-pooled-direct.md) | 60 | 2.983× | 2.346× | 1,717.36 | 4,028.61 | -296.94 | 11/14 | 13.9–350.3 |
| Expanded 18 | [Run 1](v47-expanded.md) | 16 | 2.753× | 2.179× | 2,669.09 | 5,816.13 | -238.98 | 13/18 | 12.3–119.8 |
| Expanded 18 | [Run 2](v47-repeat-expanded.md) | 16 | 2.674× | 2.035× | 4,205.20 | 8,558.48 | -74.04 | 12/18 | 18.4–91.0 |
| Expanded 18 | [Run 3](v47-third-expanded.md) | 16 | 2.720× | 2.227× | 2,591.82 | 5,770.74 | -293.55 | 14/18 | 14.3–23.4 |
| Expanded 18 | [All runs](v47-pooled-expanded.md) | 48 | 2.703× | 2.131× | 3,004.91 | 6,404.32 | -197.25 | 13/18 | 12.3–119.8 |

The archived workload script changed between campaigns. The only differences add generated equality and group-size tests outside both panels. All archived files passed their own checksum checks. The comparison requires byte-for-byte agreement outside these unrelated branches. [First script](v47-drivers/benchmarks/vm/scan_cases.sh) · [Third script](v47-third-drivers/benchmarks/vm/scan_cases.sh)
