# Paired Parquet trials

[Method and validation](README.md) · [Priority queue](../../../PLAN.md#priority-queue)

Each row shows seven measured trials after one warmup. Times are medians
in milliseconds. Ratios are medians of paired trials and can differ from
ratios of the displayed medians. Larger ratios favor the candidate. The
100M results were sensitive to host memory pressure.

## Current reader against DuckDB 2.0.1

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q5-100m-8 | 891.72 | 596.71 | 0.84× |
| Q6-100m-8 | 1099.16 | 670.80 | 0.62× |
| Q5-8m-8 | 67.96 | 47.75 | 0.70× |
| Q6-8m-8 | 136.72 | 69.92 | 0.51× |
| Q5-8m-1 | 123.05 | 179.46 | 1.45× |
| Q6-8m-1 | 360.90 | 289.84 | 0.89× |
| Q9-8m-8 | 108.42 | 61.57 | 0.57× |
| Q11-8m-8 | 35.54 | 22.98 | 0.68× |
| Q14-8m-8 | 210.78 | 126.72 | 0.61× |
| Q9-8m-1 | 242.52 | 226.09 | 0.94× |
| Q11-8m-1 | 79.49 | 72.96 | 0.86× |
| Q14-8m-1 | 481.96 | 540.74 | 1.14× |
| Q2 | 5.21 | 8.98 | 1.74× |
| Q8 | 5.83 | 9.13 | 1.60× |
| Q21 | 183.19 | 244.42 | 1.40× |
| tpch-slice-original | 2.35 | 5.23 | 2.25× |
| tpch-slice-measure | 1.94 | 4.27 | 2.28× |
| tpch-slice-integer | 2.12 | 4.69 | 2.51× |
| tpch-date-1 | 1.85 | 4.75 | 2.74× |
| taxi-date-1 | 65.51 | 51.65 | 0.80× |
| tpch-date-8 | 3.88 | 3.51 | 0.81× |
| taxi-date-8 | 35.86 | 29.79 | 0.85× |
| phrases-in-2 | 53.14 | 64.88 | 1.41× |
| phrases-in-64 | 46.24 | 66.75 | 1.43× |
| models-in-2 | 8.98 | 21.14 | 2.40× |

## Four probes against sixteen and DuckDB

The only differences between the two reader builds in this experiment
are the five instructions controlling the initial search length.
The release also adds INT32 DATE validation.

| Case | Control ms | Candidate ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q5-8m-8 | 53.20 | 56.07 | 43.83 | 0.92× | 0.78× |
| Q6-8m-8 | 140.85 | 142.54 | 100.42 | 1.03× | 0.71× |
| Q5-8m-1 | 103.21 | 117.22 | 164.44 | 0.88× | 1.40× |
| Q6-8m-1 | 291.14 | 284.52 | 268.93 | 1.04× | 0.95× |
| Q5-100m-8 | 1094.69 | 980.08 | 842.93 | 1.24× | 0.79× |
| Q6-100m-8 | 1752.85 | 1018.25 | 1001.27 | 1.53× | 0.92× |
| Q9-8m-8 | 98.02 | 92.05 | 59.85 | 1.06× | 0.65× |
| Q11-8m-8 | 37.03 | 37.59 | 25.42 | 1.04× | 0.71× |
| Q14-8m-8 | 254.37 | 322.62 | 198.41 | 1.02× | 0.60× |
| Q9-8m-1 | 252.72 | 253.91 | 229.33 | 0.99× | 0.88× |
| Q11-8m-1 | 89.72 | 81.34 | 73.10 | 1.15× | 0.88× |
| Q14-8m-1 | 466.94 | 460.61 | 479.81 | 1.01× | 1.06× |

## Reader before the probe and date changes

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q5-100m-8 | 1056.59 | 687.90 | 0.61× |
| Q6-100m-8 | 1427.30 | 987.13 | 0.68× |
| Q5-8m-8 | 58.05 | 54.00 | 0.88× |
| Q6-8m-8 | 189.57 | 94.47 | 0.44× |
| Q5-8m-1 | 121.04 | 171.76 | 1.40× |
| Q6-8m-1 | 298.83 | 283.94 | 0.94× |
| Q9-8m-8 | 104.89 | 67.06 | 0.69× |
| Q11-8m-8 | 45.36 | 32.35 | 0.69× |
| Q14-8m-8 | 266.29 | 164.22 | 0.58× |
| Q9-8m-1 | 298.15 | 245.40 | 0.89× |
| Q11-8m-1 | 86.47 | 72.10 | 0.79× |
| Q14-8m-1 | 434.04 | 492.18 | 1.09× |
| Q2 | 6.48 | 10.08 | 1.46× |
| Q8 | 8.57 | 11.93 | 1.39× |
| Q21 | 257.73 | 326.57 | 1.27× |
| tpch-slice-original | 1.93 | 4.00 | 2.07× |
| tpch-slice-measure | 1.71 | 3.67 | 2.21× |
| tpch-slice-integer | 1.89 | 4.32 | 2.22× |

## Full grouped top tens and phrase controls at the v20 checkpoint

This sweep predates decimal and long-list changes. The 100M workloads
use eight workers. The smaller phrase tests compare file and row-group scheduling.

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q13-100m-8 | 2705.11 | 1163.50 | 0.39× |
| Q14-100m-8 | 6619.59 | 1841.71 | 0.52× |
| Q9-100m-8 | 4458.14 | 805.44 | 0.18× |
| Q11-100m-8 | 314.61 | 299.83 | 0.97× |
| model-8m | 10.18 | 17.61 | 1.73× |
| phrase-1m-1 | 37.73 | 15.10 | 0.48× |
| phrase-1m-8 | 40.34 | 24.67 | 0.60× |
| phrase-8m-8 | 293.54 | 218.77 | 0.68× |
| phrase-8m-rg | 177.60 | 143.25 | 0.84× |
| phrase-8m-1 | 420.30 | 452.27 | 1.08× |

## Long-list prefilter against v21 linear membership and DuckDB

| Case | Control ms | Candidate ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| phrases-in-2 | 76.64 | 63.38 | 121.04 | 1.20× | 1.30× |
| phrases-in-64 | 363.28 | 74.30 | 124.45 | 4.62× | 1.80× |
| models-in-2 | 7.67 | 8.16 | 20.90 | 0.92× | 2.62× |
| contains-shared-plain | 48.74 | 47.96 | 57.99 | 1.02× | 1.13× |
| contains-varied-plain | 13.72 | 12.71 | 14.82 | 0.93× | 1.03× |
| in-4-first-plain | 42.85 | 9.35 | 23.46 | 5.01× | 2.51× |
| in-4-last-plain | 32.16 | 7.13 | 17.03 | 4.55× | 2.54× |
| in-64-first-plain | 341.65 | 8.51 | 18.45 | 43.30× | 2.22× |
| in-64-last-plain | 311.06 | 14.43 | 24.06 | 20.04× | 1.72× |
| contains-shared-dict | 4.11 | 4.34 | 10.80 | 0.98× | 2.34× |
| contains-varied-dict | 3.15 | 4.57 | 5.49 | 1.16× | 1.71× |
| in-4-first-dict | 3.41 | 3.23 | 7.32 | 1.05× | 2.08× |
| in-4-last-dict | 3.10 | 2.87 | 5.53 | 1.07× | 1.98× |
| in-64-first-dict | 5.19 | 3.03 | 5.84 | 1.68× | 2.00× |
| in-64-last-dict | 5.14 | 2.92 | 5.95 | 1.75× | 2.07× |

## Page-local combining against v19 shared updates and DuckDB

| Case | Control ms | Candidate ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| spread-0-8 | 135.75 | 107.50 | 83.00 | 1.01× | 1.02× |
| spread-1-8 | 129.84 | 60.60 | 64.98 | 2.22× | 1.10× |
| hot-0-8 | 63.09 | 53.38 | 70.77 | 1.02× | 1.26× |
| hot-1-8 | 235.59 | 67.51 | 84.39 | 3.37× | 1.07× |
| spread-0-1 | 312.99 | 285.78 | 264.37 | 1.09× | 0.89× |
| spread-1-1 | 276.62 | 257.74 | 250.64 | 1.06× | 0.97× |
| hot-0-1 | 239.59 | 202.11 | 324.54 | 1.02× | 1.52× |
| hot-1-1 | 455.60 | 332.31 | 378.93 | 0.89× | 1.09× |
| model-8m | 11.89 | 16.20 | 14.05 | 0.89× | 1.03× |
| phrase-1m-1 | 15.14 | 15.39 | 12.42 | 1.00× | 0.82× |
| phrase-1m-8 | 19.43 | 23.98 | 18.72 | 0.97× | 0.67× |
| phrase-8m-8 | 361.88 | 382.19 | 272.07 | 1.34× | 0.67× |
| phrase-8m-rg | 163.92 | 204.37 | 126.16 | 1.05× | 0.68× |
| phrase-8m-1 | 360.59 | 322.65 | 401.50 | 1.08× | 1.22× |

## Compact initial range with sixteen probes against flat sets and DuckDB

| Case | Control ms | Candidate ms | DuckDB ms | Control / candidate | DuckDB / candidate |
|---|---:|---:|---:|---:|---:|
| Q5-8m-8 | 332.13 | 59.30 | 61.47 | 5.99× | 1.05× |
| Q6-8m-8 | 716.36 | 461.37 | 278.32 | 1.67× | 0.62× |
| Q5-8m-1 | 289.91 | 106.82 | 169.05 | 2.42× | 1.46× |
| Q6-8m-1 | 432.20 | 348.12 | 312.71 | 1.32× | 0.92× |
| Q9-8m-8 | 467.36 | 119.74 | 80.23 | 4.56× | 0.77× |
| Q11-8m-8 | 94.05 | 46.36 | 38.06 | 2.31× | 0.71× |
| Q14-8m-8 | 556.51 | 399.37 | 277.14 | 1.45× | 0.69× |
| Q9-8m-1 | 872.10 | 529.07 | 503.62 | 1.67× | 1.02× |
| Q11-8m-1 | 227.51 | 100.18 | 89.51 | 2.07× | 0.82× |
| Q14-8m-1 | 798.86 | 488.41 | 587.65 | 1.55× | 1.20× |
| Q5-100m-8 | 1709.23 | 1659.84 | 1370.03 | 0.96× | 1.07× |
| Q6-100m-8 | 2225.78 | 1964.82 | 1956.42 | 0.88× | 0.99× |
