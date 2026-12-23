## Reproduction checks for v47

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 16 | 18 | 14 | 2.72× | 2.73 / 2.69 | 2.23× | 2.24 / 2.30 |
| Apple local | 14 | 20 | 14 | 11 | 3.03× | 2.90 / 3.12 | 2.48× | 2.31 / 2.53 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 2.63–2.80× | 2.01–2.40× |
| Apple local | 2.93–3.10× | 2.32–2.58× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v47-third-expanded-a](v47-third-expanded-a.csv) · [v47-third-expanded-b](v47-third-expanded-b.csv)
* Apple local · [v47-third-direct-a](v47-third-direct-a.csv) · [v47-third-direct-b](v47-third-direct-b.csv)
