# Matched archive replays

[Dashboard](../../../PROGRESS.html) · [Method and original campaigns](history.md)

The two time columns use separate medians. Speedup is the median of DuckDB time divided by ZeroLang time within each measured round. The reverse pass visits both versions and queries in the opposite order. Wins count rounds where ZeroLang finished first. All runs include output, exclude a warmup and verify the result after timing.

## substring · 17 versions · 136 paired timings

2026-12-23 07:29 to 2026-12-23 07:36 UTC. One-minute host load ranged from 17.48 to 48.51 on 10 logical CPUs.

[Forward](history-substring/a.txt) · [Reverse](history-substring/b.txt) · [Forward load](history-substring/a-load.csv) · [Reverse load](history-substring/b-load.csv)

### google100

| Build | ZeroLang ms | DuckDB ms | Paired speedup | Forward | Reverse | Wins |
|---|---:|---:|---:|---:|---:|---:|
| v18 | 1540.68 | 1611.10 | 0.99× | 1.08× | 0.97× | 3/8 |
| v20 | 1299.27 | 1465.76 | 1.19× | 1.39× | 1.00× | 6/8 |
| v24 | 1158.94 | 1163.42 | 1.01× | 1.00× | 1.02× | 4/8 |
| v27 | 1445.99 | 1248.31 | 0.93× | 0.94× | 0.86× | 0/8 |
| v29 | 1255.24 | 1368.09 | 1.06× | 1.15× | 0.95× | 5/8 |
| v31 | 1579.88 | 1449.59 | 0.93× | 1.09× | 0.83× | 2/8 |
| v32 | 1247.46 | 1253.84 | 0.99× | 1.11× | 0.89× | 4/8 |
| v34 | 570.41 | 1217.78 | 2.17× | 2.17× | 2.20× | 8/8 |
| v36 | 483.64 | 1217.69 | 2.66× | 2.32× | 3.01× | 8/8 |
| v38 | 545.02 | 1414.74 | 3.04× | 3.22× | 3.04× | 8/8 |
| v40 | 455.64 | 1443.49 | 3.06× | 2.70× | 3.40× | 8/8 |
| v42 | 488.03 | 1219.60 | 2.65× | 2.65× | 2.79× | 8/8 |
| v43 | 500.43 | 1441.73 | 2.77× | 2.54× | 3.06× | 8/8 |
| v44 | 557.17 | 1441.27 | 2.58× | 2.82× | 2.20× | 8/8 |
| v45 | 486.75 | 1417.23 | 2.89× | 2.79× | 3.22× | 8/8 |
| v46 | 504.00 | 1141.97 | 2.40× | 2.40× | 2.56× | 7/8 |
| v47 | 545.18 | 1255.36 | 2.35× | 2.33× | 2.35× | 8/8 |

