# Matched archive replays

[Dashboard](../../../PROGRESS.html) · [Method and original campaigns](history.md)

The two time columns use separate medians. Speedup is the median of DuckDB time divided by ZeroLang time within each measured round. The reverse pass visits both versions and queries in the opposite order. Wins count rounds where ZeroLang finished first. All runs include output, exclude a warmup and verify the result after timing.

## composite100 · 14 versions · 112 paired timings

2026-12-23 06:55 to 2026-12-23 06:59 UTC. One-minute host load ranged from 22.34 to 34.20 on 10 logical CPUs.

[Forward](history-composite100/a.txt) · [Reverse](history-composite100/b.txt) · [Forward load](history-composite100/a-load.csv) · [Reverse load](history-composite100/b-load.csv)

### report-Q15-100

| Build | ZeroLang ms | DuckDB ms | Paired speedup | Forward | Reverse | Wins |
|---|---:|---:|---:|---:|---:|---:|
| v27 | 1387.44 | 657.10 | 0.48× | 0.43× | 0.52× | 0/8 |
| v29 | 1317.21 | 602.81 | 0.46× | 0.55× | 0.43× | 0/8 |
| v31 | 1178.35 | 664.10 | 0.56× | 0.54× | 0.56× | 1/8 |
| v32 | 1107.97 | 597.02 | 0.54× | 0.55× | 0.53× | 0/8 |
| v34 | 1219.28 | 647.77 | 0.63× | 0.53× | 0.64× | 1/8 |
| v36 | 1003.30 | 620.91 | 0.61× | 0.69× | 0.60× | 0/8 |
| v38 | 1011.96 | 588.53 | 0.53× | 0.58× | 0.52× | 0/8 |
| v40 | 1038.51 | 595.69 | 0.59× | 0.56× | 0.63× | 0/8 |
| v42 | 1058.80 | 701.49 | 0.65× | 0.65× | 0.70× | 0/8 |
| v43 | 1098.00 | 581.49 | 0.53× | 0.48× | 0.58× | 0/8 |
| v44 | 640.05 | 594.62 | 1.03× | 1.05× | 1.03× | 4/8 |
| v45 | 493.14 | 555.86 | 1.09× | 1.09× | 1.09× | 6/8 |
| v46 | 387.87 | 594.70 | 1.56× | 1.46× | 1.56× | 8/8 |
| v47 | 368.01 | 576.21 | 1.55× | 1.68× | 1.53× | 8/8 |

