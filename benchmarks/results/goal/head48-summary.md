## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 17 to 22 in A and 17 to 72 in B.

The 6 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| rank-head | Panel cases | 1.015× | 1.83× | 1.009× | 1.88× | 1/6 |
| rank-head | Other inputs | 1.001× | 1.09× | 1.017× | 0.87× | 4/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 3-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### rank-head

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q13 phrase ranking | 1.050× | 0.933× | 1.015× | 0.975–1.032× | 0.98× | 1.51× | 1 / 1 |
| Q37 URL ranking | 0.987× | 1.030× | 1.013× | 0.996–1.014× | 1.03× | 2.01× | 0 / 0 |
| Q38 Title ranking | 0.960× | 1.014× | 0.999× | 0.968–1.007× | 1.02× | 2.42× | 0 / 0 |
| top8 | 1.024× | 1.040× | 1.024× | 1.013–1.050× | 1.05× | 1.27× | 0 / 0 |
| self-hot-group | 0.960× | 1.026× | 0.999× | 0.967–1.012× | 1.02× | 1.46× | 0 / 0 |
| self-dict-group | 1.014× | 0.978× | 0.989× | 0.981–1.010× | 1.00× | 1.59× | 0 / 0 |
| self-spread-group | 0.963× | 0.926× | 0.949× | 0.938–0.969× | 0.94× | 1.53× | 0 / 0 |
| self-many-group | 1.062× | 0.915× | 1.005× | 0.970–1.061× | 1.03× | 0.87× | 0 / 0 |
| equal-none-border-group | 1.006× | 1.090× | 1.036× | 0.990–1.050× | 1.02× | 0.89× | 0 / 0 |
| equal-snappy-medium-group | 1.017× | 0.984× | 1.001× | 0.994–1.006× | 1.00× | 0.86× | 0 / 0 |
| equal-none-longer-group | 0.980× | 1.007× | 0.991× | 0.972–0.995× | 0.99× | 1.22× | 0 / 0 |
| short-be16-group | 1.039× | 0.923× | 0.990× | 0.968–0.994× | 0.99× | 0.79× | 0 / 0 |
| short-collisions-group | 0.989× | 1.025× | 0.998× | 0.991–1.009× | 0.99× | 0.84× | 0 / 0 |
| many-dense-SNAPPY-group | 0.956× | 0.948× | 0.948× | 0.944–0.954× | 0.96× | 0.58× | 0 / 0 |
| URL-sparse-SNAPPY-group | 1.005× | 1.049× | 1.027× | 1.006–1.038× | 1.02× | 1.22× | 0 / 0 |
| Title-dense-SNAPPY-group | 0.896× | 0.978× | 0.960× | 0.921–0.973× | 0.95× | 1.08× | 0 / 0 |
| large-17-group | 1.045× | 0.954× | 1.036× | 0.975–1.047× | 1.02× | 0.61× | 0 / 0 |
| Q6 distinct phrases | 0.996× | 0.998× | 0.996× | 0.992–1.000× | 1.01× | 1.61× | 1 / 2 |
| Q14 distinct users by phrase | 1.067× | 0.924× | 1.021× | 1.004–1.054× | 1.04× | 2.04× | 0 / 0 |
| Q15 engine and phrase ranking | 1.036× | 1.045× | 1.045× | 1.028–1.063× | 1.03× | 1.58× | 0 / 0 |
| report-Q9-8 | 1.001× | 1.023× | 1.008× | 0.996–1.018× | 1.00× | 1.20× | 0 / 0 |
| exact-URL-8 | 0.978× | 1.057× | 1.006× | 0.991–1.022× | 1.02× | 1.33× | 0 / 0 |
| users8 | 1.092× | 0.999× | 1.063× | 1.048–1.073× | 1.02× | 2.50× | 0 / 0 |

[head48-a](head48-a.csv) · [head48-b](head48-b.csv)
