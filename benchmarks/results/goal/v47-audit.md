## Reproduction checks for v47

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 16 | 18 | 13 | 2.75× | 2.79 / 2.72 | 2.18× | 2.36 / 2.00 |
| Apple local | 14 | 20 | 14 | 11 | 3.00× | 3.00 / 2.90 | 2.51× | 2.37 / 1.93 |
| Docker host files with v32 | 14 | 12 | 14 | 10 | 2.77× | 3.00 / 2.51 | 1.60× | 2.08 / 1.54 |
| Apple host files | 14 | 8 | 13 | 10 | 2.31× | 2.09 / 2.64 | 1.42× | 1.11 / 2.11 |
| Apple cold files | 8 | 8 | 7 | 4 | 1.90× | 1.86 / 1.85 | 1.83× | 1.52 / 2.22 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 2.66–2.82× | 1.92–2.39× |
| Apple local | 2.90–3.13× | 2.05–3.05× |
| Docker host files with v32 | 2.60–2.90× | 1.45–1.97× |
| Apple host files | 2.16–2.50× | 1.08–1.97× |
| Apple cold files | 1.69–2.19× | 1.53–2.38× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v47-expanded-a](v47-expanded-a.csv) · [v47-expanded-b](v47-expanded-b.csv)
* Apple local · [v47-direct-a](v47-direct-a.csv) · [v47-direct-b](v47-direct-b.csv)
* Docker host files with v32 · [v47-docker-a](v47-docker-a.csv) · [v47-docker-b](v47-docker-b.csv)
* Apple host files · [v47-mounted-a](v47-mounted-a.csv) · [v47-mounted-b](v47-mounted-b.csv)
* Apple cold files · [v47-cold-a](v47-cold-a.csv) · [v47-cold-b](v47-cold-b.csv)
