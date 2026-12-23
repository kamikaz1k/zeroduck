## Paired diagnostics against v47 and DuckDB

Apple guest, cold guest files. Each case includes 8 measured rounds, 4 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. One-minute Mac load ranged from 12 to 14 in A and 13 to 19 in B.

The 8 included queries from the expanded panel and the 0 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| read-next | Panel cases | 0.915× | 2.13× | 0.810× | 2.25× | 0/8 |
| read-ready | Panel cases | 0.941× | 2.17× | 0.853× | 2.37× | 1/8 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### read-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 0.892× | 1.053× | 0.970× | 0.892–1.053× | 0.97× | 2.25× | 8 / 8 |
| Q8 grouped count | 0.989× | 0.916× | 0.975× | 0.916–0.989× | 0.99× | 2.60× | 8 / 8 |
| Q37 URL ranking | 0.824× | 1.045× | 1.004× | 0.824–1.045× | 0.97× | 1.97× | 8 / 8 |
| Q38 Title ranking | 0.882× | 1.050× | 1.001× | 0.882–1.050× | 0.97× | 1.91× | 8 / 8 |
| Q5 distinct users | 1.157× | 0.983× | 1.020× | 0.983–1.157× | 1.04× | 2.68× | 8 / 8 |
| Q6 distinct phrases | 0.868× | 0.859× | 0.868× | 0.859–0.868× | 0.91× | 1.53× | 8 / 8 |
| Q13 phrase ranking | 0.718× | 0.782× | 0.729× | 0.718–0.782× | 0.80× | 1.40× | 8 / 8 |
| Q21 URL contains | 0.711× | 0.800× | 0.800× | 0.711–0.800× | 0.85× | 3.30× | 8 / 8 |

### read-ready

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 0.997× | 1.019× | 0.997× | 0.997–1.019× | 0.98× | 2.24× | 8 / 8 |
| Q8 grouped count | 1.034× | 0.899× | 1.010× | 0.899–1.034× | 1.01× | 2.66× | 8 / 8 |
| Q37 URL ranking | 0.955× | 1.010× | 0.984× | 0.955–1.010× | 0.96× | 2.02× | 8 / 8 |
| Q38 Title ranking | 0.887× | 0.840× | 0.886× | 0.840–0.887× | 0.98× | 1.88× | 8 / 8 |
| Q5 distinct users | 1.066× | 0.925× | 0.947× | 0.925–1.066× | 0.97× | 2.66× | 8 / 8 |
| Q6 distinct phrases | 1.001× | 1.009× | 1.001× | 1.001–1.009× | 1.00× | 1.78× | 8 / 8 |
| Q13 phrase ranking | 0.848× | 1.008× | 0.900× | 0.848–1.008× | 0.92× | 1.41× | 8 / 8 |
| Q21 URL contains | 0.812× | 0.852× | 0.821× | 0.812–0.852× | 0.94× | 3.27× | 8 / 8 |

[cold48-a](cold48-a.csv) · [cold48-b](cold48-b.csv)
