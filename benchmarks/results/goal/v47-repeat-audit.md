## Reproduction checks for v47

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 16 | 18 | 12 | 2.67× | 2.58 / 2.72 | 2.04× | 2.18 / 1.93 |
| Apple local | 14 | 20 | 14 | 9 | 2.84× | 2.71 / 2.93 | 1.68× | 1.67 / 1.65 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 2.54–2.74× | 1.71–2.34× |
| Apple local | 2.64–3.03× | 1.18–2.15× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v47-repeat-expanded-a](v47-repeat-expanded-a.csv) · [v47-repeat-expanded-b](v47-repeat-expanded-b.csv)
* Apple local · [v47-repeat-direct-a](v47-repeat-direct-a.csv) · [v47-repeat-direct-b](v47-repeat-direct-b.csv)
