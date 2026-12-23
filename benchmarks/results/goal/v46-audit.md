## Reproduction checks for v46

Forward and reverse orders are audited separately. Each row uses the same reader, DuckDB build and monotonic timer. The original 14 queries, eight cold controls and 18-query expansion each have separate scores. No timings are pooled across rows.

| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple expanded | 18 | 16 | 18 | 12 | 2.47× | 2.44 / 2.47 | 1.99× | 2.06 / 1.99 |
| Apple local | 14 | 20 | 14 | 11 | 2.77× | 2.75 / 2.74 | 2.30× | 2.27 / 2.47 |
| Docker host files with v32 | 14 | 12 | 14 | 10 | 2.64× | 2.63 / 2.58 | 1.81× | 1.74 / 1.96 |
| Apple host files | 14 | 8 | 14 | 7 | 2.02× | 2.05 / 1.96 | 1.43× | 1.53 / 1.23 |
| Apple cold files | 8 | 8 | 8 | 5 | 2.08× | 2.08 / 2.09 | 1.94× | 2.02 / 1.98 |

### Sensitivity to round selection

Central 95% of 4,000 bootstrap replicates. Each replicate resamples complete rotations with replacement within each query and order. The paired engines stay together and query weights stay fixed. This describes variability inside these runs. It cannot capture variation between machines, sustained background load or the choice of queries.

| Panel | Geometric | Sum ratio |
|---|---:|---:|
| Apple expanded | 2.40–2.51× | 1.87–2.17× |
| Apple local | 2.69–2.81× | 1.99–2.52× |
| Docker host files with v32 | 2.54–2.72× | 1.69–2.09× |
| Apple host files | 1.91–2.08× | 0.95–1.72× |
| Apple cold files | 2.01–2.21× | 1.89–2.27× |

Each run includes all warmups and complete, ordered engine rotations. Every recorded result digest matches across all panels that ran that case. Each timing has a matching raw resource record.

* Apple expanded · [v46-expanded-a](v46-expanded-a.csv) · [v46-expanded-b](v46-expanded-b.csv)
* Apple local · [v46-direct-a](v46-direct-a.csv) · [v46-direct-b](v46-direct-b.csv)
* Docker host files with v32 · [v46-docker-a](v46-docker-a.csv) · [v46-docker-b](v46-docker-b.csv)
* Apple host files · [v46-mounted-a](v46-mounted-a.csv) · [v46-mounted-b](v46-mounted-b.csv)
* Apple cold files · [v46-cold-a](v46-cold-a.csv) · [v46-cold-b](v46-cold-b.csv)
