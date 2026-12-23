## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 17 to 30 in A and 13 to 19 in B.

The 15 included queries from the expanded panel and the 0 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| read-next | Panel cases | 1.023× | 2.81× | 1.020× | 2.25× | 8/15 |
| read-ready | Panel cases | 1.013× | 2.79× | 1.027× | 2.26× | 5/15 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### read-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 1.056× | 0.943× | 0.963× | 0.945–1.020× | 0.95× | 7.43× | 0 / 0 |
| Q8 grouped count | 1.006× | 1.002× | 1.002× | 0.993–1.015× | 0.99× | 9.46× | 0 / 0 |
| Q37 URL ranking | 1.015× | 1.035× | 1.028× | 1.015–1.035× | 1.02× | 2.11× | 0 / 0 |
| Q38 Title ranking | 1.016× | 1.011× | 1.016× | 1.003–1.023× | 0.99× | 2.65× | 0 / 0 |
| Q5 distinct users | 1.000× | 0.946× | 0.973× | 0.946–0.991× | 0.98× | 2.76× | 1 / 0 |
| Q6 distinct phrases | 1.210× | 1.225× | 1.223× | 1.175–1.271× | 1.23× | 1.66× | 0 / 1 |
| Q13 phrase ranking | 1.029× | 1.067× | 1.048× | 1.029–1.051× | 1.04× | 1.68× | 1 / 3 |
| Q21 URL contains | 1.019× | 1.050× | 1.035× | 1.000–1.071× | 1.05× | 3.26× | 0 / 1 |
| Q9 distinct users by region | 1.004× | 1.013× | 1.007× | 1.000–1.013× | 1.02× | 1.91× | 6 / 5 |
| Q14 distinct users by phrase | 0.930× | 1.028× | 1.020× | 1.002–1.028× | 1.01× | 2.50× | 0 / 0 |
| Q15 engine and phrase ranking | 1.064× | 0.956× | 1.012× | 1.000–1.062× | 1.02× | 1.52× | 5 / 4 |
| URL nonempty | 0.999× | 1.014× | 1.012× | 1.010–1.014× | 1.00× | 4.60× | 0 / 0 |
| Title nonempty | 0.990× | 0.987× | 0.987× | 0.984–0.992× | 0.98× | 2.11× | 0 / 0 |
| NYC taxi | 1.076× | 1.062× | 1.070× | 1.062–1.076× | 1.06× | 2.87× | 0 / 0 |
| SF10 lineitem | 0.959× | 1.017× | 0.980× | 0.961–1.017× | 1.01× | 2.71× | 0 / 0 |

### read-ready

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q2 count | 1.029× | 1.032× | 1.032× | 0.986–1.053× | 1.01× | 7.30× | 0 / 0 |
| Q8 grouped count | 1.013× | 1.008× | 1.008× | 0.997–1.018× | 0.97× | 9.23× | 0 / 0 |
| Q37 URL ranking | 0.968× | 0.964× | 0.968× | 0.945–0.973× | 1.02× | 2.06× | 0 / 0 |
| Q38 Title ranking | 0.969× | 0.970× | 0.969× | 0.962–0.973× | 1.00× | 2.52× | 0 / 0 |
| Q5 distinct users | 0.992× | 1.030× | 1.016× | 1.009–1.030× | 1.04× | 3.01× | 1 / 1 |
| Q6 distinct phrases | 1.017× | 1.252× | 1.137× | 1.078–1.155× | 1.15× | 1.61× | 0 / 0 |
| Q13 phrase ranking | 0.981× | 0.860× | 0.916× | 0.860–0.965× | 0.90× | 1.60× | 1 / 3 |
| Q21 URL contains | 1.242× | 0.954× | 1.053× | 1.044–1.146× | 1.05× | 3.69× | 0 / 0 |
| Q9 distinct users by region | 0.914× | 0.963× | 0.944× | 0.939–0.953× | 0.96× | 1.75× | 6 / 4 |
| Q14 distinct users by phrase | 0.935× | 1.026× | 1.016× | 0.978–1.018× | 1.00× | 2.29× | 0 / 1 |
| Q15 engine and phrase ranking | 0.990× | 1.091× | 1.054× | 0.990–1.077× | 1.05× | 1.60× | 5 / 4 |
| URL nonempty | 1.007× | 1.013× | 1.010× | 1.008–1.018× | 0.90× | 4.82× | 0 / 0 |
| Title nonempty | 1.019× | 0.998× | 1.002× | 0.998–1.008× | 0.98× | 2.13× | 0 / 0 |
| NYC taxi | 1.126× | 0.962× | 1.035× | 1.005–1.072× | 1.01× | 2.69× | 0 / 0 |
| SF10 lineitem | 1.067× | 1.058× | 1.062× | 1.054–1.069× | 1.06× | 2.76× | 0 / 0 |

[read48-a](read48-a.csv) · [read48-b](read48-b.csv)
