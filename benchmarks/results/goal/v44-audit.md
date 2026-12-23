## Reproduction checks for v44

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple local | 14 | 20 | 14 | 12 | 2.91× | 2.91 / 2.85 | 2.15× | 2.26 / 2.01 |
| Apple expanded | 18 | 16 | 17 | 12 | 2.41× | 2.39 / 2.44 | 1.62× | 1.62 / 1.67 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple local | 2.83–2.96× | 2.02–2.31× |
| Apple expanded | 2.37–2.46× | 1.55–1.69× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple local · [v44-direct-a](v44-direct-a.csv) · [v44-direct-b](v44-direct-b.csv)
* Apple expanded · [v44-expanded-a](v44-expanded-a.csv) · [v44-expanded-b](v44-expanded-b.csv)
