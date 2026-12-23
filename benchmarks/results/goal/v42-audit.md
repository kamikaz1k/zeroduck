## Reproduction checks for v42

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The eight original-file controls are separate from the 14-query score. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple local | 14 | 20 | 14 | 11 | 2.91× | 2.93 / 2.91 | 2.22× | 2.28 / 2.19 |
| Apple with v32 | 14 | 12 | 14 | 12 | 2.92× | 2.88 / 3.00 | 2.31× | 2.36 / 2.22 |
| Docker host files with v32 | 14 | 12 | 14 | 11 | 2.83× | 2.82 / 2.78 | 2.06× | 2.09 / 2.09 |
| Apple host files | 14 | 8 | 14 | 9 | 2.19× | 2.25 / 2.24 | 1.49× | 1.47 / 1.45 |
| Apple cold files | 8 | 8 | 8 | 4 | 1.95× | 2.03 / 1.87 | 2.02× | 2.14 / 1.91 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple local | 2.86–2.96× | 2.06–2.37× |
| Apple with v32 | 2.88–2.98× | 2.15–2.42× |
| Docker host files with v32 | 2.74–2.89× | 1.96–2.21× |
| Apple host files | 2.14–2.24× | 1.23–1.54× |
| Apple cold files | 1.90–2.04× | 1.79–2.18× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple local · [v42-direct-a](v42-direct-a.csv) · [v42-direct-b](v42-direct-b.csv)
* Apple with v32 · [v42-apple-a](v42-apple-a.csv) · [v42-apple-b](v42-apple-b.csv)
* Docker host files with v32 · [v42-docker-a](v42-docker-a.csv) · [v42-docker-b](v42-docker-b.csv)
* Apple host files · [v42-host-a](v42-host-a.csv) · [v42-host-b](v42-host-b.csv)
* Apple cold files · [v42-cold-a](v42-cold-a.csv) · [v42-cold-b](v42-cold-b.csv)
