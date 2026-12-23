## Reproduction checks for v43

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 8 | 14 | 12 | 1.98× | 1.98 / 1.96 | 1.11× | 1.13 / 1.04 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 1.94–2.05× | 1.03–1.29× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v43-expanded-a](v43-expanded-a.csv) · [v43-expanded-b](v43-expanded-b.csv)
