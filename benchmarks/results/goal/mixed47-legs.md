# First request, second pass and workspace costs

The [full sequences](mixed47.md) ran twice per process. A starts with taxi and B with Q15. The first timed request in a new session includes launching it. The corresponding second request follows 17 different queries. Median paired differences include differences in input caching and scheduling. They do not isolate launch time alone. For comparison, v47 launches on both calls and DuckDB is already open.

| Order | Engine | First request ms | Repeat ms | Paired change ms | Shutdown ms |
|---|---|---:|---:|---:|---:|
| A | duck | 122.19 | 63.92 | +60.38 | 0.00 |
| A | v47 | 66.74 | 63.59 | +8.15 | 0.00 |
| A | channel-fresh | 59.66 | 41.82 | +12.28 | 0.23 |
| A | channel-keys | 53.09 | 93.74 | -43.80 | 16.50 |
| A | channel-small | 56.38 | 106.27 | -57.57 | 17.67 |
| A | channel-all | 53.65 | 82.86 | -20.56 | 24.44 |
| B | duck | 789.21 | 1568.70 | -729.47 | 0.00 |
| B | v47 | 751.08 | 459.61 | +267.00 | 0.00 |
| B | channel-fresh | 539.72 | 543.47 | +24.59 | 0.20 |
| B | channel-keys | 486.23 | 474.63 | +67.45 | 15.98 |
| B | channel-small | 742.08 | 505.54 | -48.82 | 17.14 |
| B | channel-all | 632.81 | 578.16 | -33.66 | 22.27 |

## Cost of each memory change

The comparison is paired by block and pass. Ratios above 1, positive savings and fewer faults favor the reader on the right. Memory is the increase in peak RSS after a reply within that list. The final column gives just the Q15 change. Every time is in milliseconds. The two passes in a block share a process.

| Change | Pass | A | B | Combined | Saved ms | Wins | Fewer faults | Extra MiB | Q15 saved ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 → channel-fresh | 1 | 1.126× | 1.295× | 1.216× | +789.15 | 10/12 | +5,597 | +0.1 | +53.16 |
| v47 → channel-fresh | 2 | 1.134× | 1.142× | 1.141× | +519.65 | 8/12 | +5,980 | +0.1 | +14.88 |
| v47 → channel-fresh | All | 1.126× | 1.226× | 1.149× | +548.02 | 18/24 | +5,644 | +0.1 | +23.85 |
| channel-fresh → channel-keys | 1 | 0.899× | 0.967× | 0.967× | -147.68 | 6/12 | +260,216 | +510.4 | +19.75 |
| channel-fresh → channel-keys | 2 | 0.829× | 1.006× | 0.918× | -280.62 | 5/12 | +259,032 | +510.4 | +42.84 |
| channel-fresh → channel-keys | All | 0.829× | 0.967× | 0.924× | -280.62 | 11/24 | +259,666 | +510.4 | +34.96 |
| channel-keys → channel-small | 1 | 1.231× | 0.840× | 0.905× | -552.41 | 5/12 | +20,936 | +16.0 | +16.62 |
| channel-keys → channel-small | 2 | 1.209× | 0.825× | 0.894× | -475.50 | 4/12 | +24,746 | +16.0 | +0.41 |
| channel-keys → channel-small | All | 1.231× | 0.838× | 0.896× | -475.50 | 9/24 | +22,896 | +16.0 | +12.92 |
| channel-small → channel-all | 1 | 0.982× | 1.277× | 1.073× | +260.05 | 7/12 | +96,222 | +112.1 | +44.69 |
| channel-small → channel-all | 2 | 0.830× | 0.927× | 0.860× | -647.15 | 4/12 | +117,067 | +112.0 | -25.84 |
| channel-small → channel-all | All | 0.877× | 0.985× | 0.941× | -283.94 | 11/24 | +112,123 | +112.0 | +0.99 |
| channel-fresh → channel-all | 1 | 1.049× | 0.710× | 0.844× | -699.62 | 4/12 | +376,908 | +638.4 | +44.07 |
| channel-fresh → channel-all | 2 | 0.877× | 0.669× | 0.788× | -1086.20 | 4/12 | +402,648 | +638.4 | +85.86 |
| channel-fresh → channel-all | All | 0.963× | 0.710× | 0.804× | -951.18 | 8/24 | +391,877 | +638.4 | +49.50 |
