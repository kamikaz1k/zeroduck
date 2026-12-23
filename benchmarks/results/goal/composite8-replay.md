# Matched archive replays

[Dashboard](../../../PROGRESS.html) · [Method and original campaigns](history.md)

The two time columns use separate medians. Speedup is the median of DuckDB time divided by ZeroLang time within each measured round. The reverse pass visits both versions and queries in the opposite order. Wins count rounds where ZeroLang finished first. All runs include output, exclude a warmup and verify the result after timing.

## composite8 · 21 versions · 168 paired timings

2026-12-23 06:38 to 2026-12-23 06:39 UTC. One-minute host load ranged from 14.28 to 26.18 on 10 logical CPUs.

[Forward](history-composite8/a.txt) · [Reverse](history-composite8/b.txt) · [Forward load](history-composite8/a-load.csv) · [Reverse load](history-composite8/b-load.csv)

### report-Q15-8

| Build | ZeroLang ms | DuckDB ms | Paired speedup | Forward | Reverse | Wins |
|---|---:|---:|---:|---:|---:|---:|
| v27 | 143.85 | 57.95 | 0.40× | 0.34× | 0.42× | 0/8 |
| v28 | 139.73 | 64.49 | 0.46× | 0.49× | 0.40× | 0/8 |
| v29 | 150.40 | 66.11 | 0.45× | 0.47× | 0.41× | 1/8 |
| v30 | 147.23 | 67.55 | 0.46× | 0.45× | 0.46× | 1/8 |
| v31 | 138.69 | 65.66 | 0.47× | 0.46× | 0.49× | 0/8 |
| v32 | 127.20 | 58.98 | 0.46× | 0.47× | 0.46× | 0/8 |
| v33 | 118.78 | 59.79 | 0.51× | 0.48× | 0.53× | 0/8 |
| v34 | 142.74 | 64.69 | 0.49× | 0.67× | 0.45× | 1/8 |
| v35 | 139.99 | 64.81 | 0.48× | 0.41× | 0.54× | 0/8 |
| v36 | 112.28 | 60.42 | 0.54× | 0.51× | 0.56× | 0/8 |
| v37 | 107.02 | 59.29 | 0.54× | 0.52× | 0.68× | 0/8 |
| v38 | 82.19 | 58.97 | 0.70× | 0.59× | 0.72× | 1/8 |
| v39 | 84.35 | 62.24 | 0.74× | 0.76× | 0.70× | 0/8 |
| v40 | 91.75 | 65.13 | 0.68× | 0.78× | 0.66× | 1/8 |
| v41 | 93.60 | 73.24 | 0.74× | 0.87× | 0.74× | 2/8 |
| v42 | 102.88 | 65.77 | 0.67× | 0.56× | 0.67× | 0/8 |
| v43 | 81.47 | 56.96 | 0.70× | 0.68× | 0.72× | 0/8 |
| v44 | 59.74 | 68.28 | 0.98× | 0.98× | 0.86× | 3/8 |
| v45 | 64.38 | 67.29 | 1.08× | 1.09× | 0.78× | 5/8 |
| v46 | 48.23 | 60.38 | 1.19× | 1.19× | 1.15× | 7/8 |
| v47 | 46.28 | 62.18 | 1.29× | 1.32× | 1.28× | 7/8 |

