## Reproduction checks for v45

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Busy core | 14 | 20 | 14 | 11 | 2.88× | 2.89 / 2.79 | 2.01× | 2.07 / 1.79 |
| Busy expanded | 18 | 16 | 18 | 12 | 2.48× | 2.33 / 2.63 | 1.70× | 1.59 / 1.47 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Busy core | 2.69–2.96× | 1.71–2.33× |
| Busy expanded | 2.34–2.62× | 1.28–2.11× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Busy core · [v45-busy-direct-a](v45-busy-direct-a.csv) · [v45-busy-direct-b](v45-busy-direct-b.csv)
* Busy expanded · [v45-busy-expanded-a](v45-busy-expanded-a.csv) · [v45-busy-expanded-b](v45-busy-expanded-b.csv)
