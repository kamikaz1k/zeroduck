## Reproduction checks for v40

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The eight original-file controls are separate from the 14-query score. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple local | 14 | 20 | 14 | 11 | 2.85× | 2.82 / 2.93 | 2.02× | 1.96 / 2.24 |
| Apple cold files | 8 | 8 | 8 | 5 | 2.03× | 2.00 / 1.99 | 2.07× | 2.29 / 1.92 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple local | 2.80–2.90× | 1.83–2.27× |
| Apple cold files | 1.87–2.12× | 1.79–2.17× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple local · [v40-a](v40-a.csv) · [v40-b](v40-b.csv)
* Apple cold files · [v40-cold-a](v40-cold-a.csv) · [v40-cold-b](v40-cold-b.csv)
