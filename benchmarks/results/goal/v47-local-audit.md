## Reproduction checks for v47

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 16 | 18 | 13 | 2.75× | 2.79 / 2.72 | 2.18× | 2.36 / 2.00 |
| Apple local | 14 | 20 | 14 | 11 | 3.00× | 3.00 / 2.90 | 2.51× | 2.37 / 1.93 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 2.66–2.82× | 1.92–2.39× |
| Apple local | 2.90–3.13× | 2.05–3.05× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v47-expanded-a](v47-expanded-a.csv) · [v47-expanded-b](v47-expanded-b.csv)
* Apple local · [v47-direct-a](v47-direct-a.csv) · [v47-direct-b](v47-direct-b.csv)
