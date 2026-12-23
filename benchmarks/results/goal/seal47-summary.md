## Paired diagnostics against gap-fast and DuckDB

Apple guest, local files. Each case includes 12 measured rounds, 6 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 47 to 64 in A and 32 to 47 in B.

The 6 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| gap-flush | Panel cases | 1.018× | 1.84× | 1.033× | 1.75× | 0/6 |
| gap-flush | Other inputs | 0.999× | 1.16× | 0.974× | 0.94× | 4/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 3-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### gap-flush

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.033× | 0.872× | 0.979× | 0.879–1.020× | 0.97× | 1.64× | 0 / 0 |
| Q13 phrase ranking | 0.753× | 0.933× | 0.868× | 0.724–0.907× | 0.85× | 1.38× | 0 / 0 |
| Q14 distinct users by phrase | 0.978× | 1.100× | 1.060× | 1.018–1.122× | 1.05× | 2.26× | 0 / 0 |
| Q15 engine and phrase ranking | 0.992× | 1.431× | 1.259× | 1.046–1.299× | 1.25× | 1.41× | 0 / 0 |
| Q37 URL ranking | 0.993× | 1.026× | 1.009× | 0.981–1.040× | 0.98× | 2.07× | 0 / 0 |
| Q38 Title ranking | 0.989× | 0.948× | 0.971× | 0.947–1.006× | 0.98× | 2.58× | 0 / 0 |
| phrases8 | 0.979× | 0.991× | 0.979× | 0.953–1.014× | 0.99× | 1.27× | 0 / 0 |
| top8 | 1.005× | 1.020× | 1.010× | 1.006–1.018× | 0.99× | 1.25× | 0 / 0 |
| exact-URL-8 | 1.007× | 1.039× | 1.023× | 1.017–1.029× | 1.02× | 1.17× | 0 / 0 |
| exact-Title-8 | 0.930× | 0.956× | 0.934× | 0.925–0.943× | 0.95× | 1.35× | 0 / 0 |
| exact-Referer-8 | 0.806× | 0.976× | 0.976× | 0.970–0.992× | 0.97× | 1.32× | 0 / 0 |
| short-be3-group | 0.993× | 1.029× | 1.008× | 0.995–1.024× | 0.99× | 1.46× | 0 / 0 |
| short-be7-group | 1.045× | 0.968× | 1.015× | 0.984–1.035× | 1.00× | 1.48× | 0 / 0 |
| self-hot-group | 0.972× | 0.984× | 0.978× | 0.960–0.983× | 0.99× | 1.38× | 0 / 0 |
| self-many-group | 0.988× | 0.989× | 0.988× | 0.968–1.009× | 1.00× | 0.88× | 0 / 0 |
| self-spread-group | 1.010× | 0.971× | 0.994× | 0.993–0.995× | 1.00× | 1.51× | 0 / 0 |
| self-many-exact | 1.162× | 1.009× | 1.038× | 1.013–1.051× | 1.01× | 1.34× | 0 / 0 |
| short-collisions-exact | 0.980× | 1.017× | 1.010× | 1.009–1.012× | 1.00× | 1.16× | 0 / 0 |
| large-8-exact | 1.078× | 1.017× | 1.017× | 0.974–1.066× | 1.01× | 0.63× | 0 / 0 |
| large-17-group | 0.895× | 1.195× | 1.024× | 0.993–1.050× | 1.03× | 0.61× | 0 / 0 |

[seal47-a](seal47-a.csv) · [seal47-b](seal47-b.csv)
