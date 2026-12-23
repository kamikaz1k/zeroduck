## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 18 to 26 in A and 15 to 18 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| carry-hash | Panel cases | 0.987× | 2.05× | 0.972× | 2.09× | 0/3 |
| carry-hash | Other inputs | 0.982× | 1.36× | 0.981× | 0.99× | 3/17 |
| carry-plain | Panel cases | 0.979× | 2.12× | 0.980× | 2.10× | 1/3 |
| carry-plain | Other inputs | 0.984× | 1.35× | 0.963× | 0.97× | 1/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### carry-hash

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.977× | 0.993× | 0.990× | 0.978–0.996× | 0.99× | 1.84× | 0 / 1 |
| Q11 distinct users by model | 0.965× | 0.994× | 0.990× | 0.988–0.992× | 0.99× | 2.27× | 0 / 0 |
| Q14 distinct users by phrase | 1.006× | 0.938× | 0.980× | 0.959–0.993× | 0.98× | 2.07× | 4 / 3 |
| report-Q9-8 | 1.016× | 1.022× | 1.020× | 1.013–1.025× | 1.01× | 1.24× | 0 / 0 |
| report-Q11-8 | 1.037× | 0.965× | 1.013× | 0.965–1.015× | 1.01× | 1.49× | 0 / 0 |
| report-Q14-8 | 0.992× | 0.985× | 0.989× | 0.985–0.992× | 0.98× | 1.68× | 0 / 0 |
| pairs-runs | 0.942× | 0.991× | 0.973× | 0.948–0.983× | 0.98× | 2.17× | 0 / 0 |
| pairs-shuffled | 0.980× | 0.985× | 0.980× | 0.977–0.990× | 1.01× | 1.36× | 0 / 0 |
| pairs-taxi | 1.001× | 0.967× | 0.984× | 0.982–0.988× | 0.97× | 0.55× | 0 / 0 |
| pairs-quantity | 0.963× | 0.963× | 0.963× | 0.959–0.968× | 0.95× | 0.86× | 0 / 0 |
| pairs-regions | 0.966× | 0.993× | 0.975× | 0.961–0.999× | 0.99× | 0.78× | 0 / 0 |
| pairs-engine | 0.973× | 1.045× | 1.007× | 0.990–1.021× | 1.01× | 1.75× | 0 / 0 |
| pairs-counter | 0.974× | 0.993× | 0.983× | 0.974–0.993× | 0.96× | 2.00× | 0 / 0 |
| pairs-refresh | 0.978× | 1.036× | 0.992× | 0.983–1.024× | 0.99× | 1.35× | 0 / 0 |
| distinct-wide | 0.855× | 0.808× | 0.839× | 0.757–0.884× | 0.83× | 1.60× | 0 / 0 |
| distinct-sparse | 1.022× | 1.008× | 1.010× | 1.008–1.014× | 1.00× | 1.06× | 0 / 0 |
| distinct-hot | 0.984× | 1.025× | 0.993× | 0.990–1.006× | 1.00× | 1.96× | 0 / 0 |
| users8 | 0.905× | 1.072× | 0.981× | 0.951–1.048× | 1.00× | 2.50× | 0 / 0 |
| distinct-one | 1.009× | 1.014× | 1.014× | 1.003–1.016× | 1.00× | 1.20× | 0 / 0 |
| report-Q15-8 | 0.984× | 1.002× | 0.994× | 0.986–1.000× | 1.00× | 1.19× | 0 / 0 |

### carry-plain

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.954× | 0.962× | 0.962× | 0.953–0.966× | 0.94× | 1.80× | 0 / 1 |
| Q11 distinct users by model | 1.008× | 1.001× | 1.003× | 1.001–1.003× | 1.00× | 2.37× | 0 / 0 |
| Q14 distinct users by phrase | 0.973× | 0.984× | 0.973× | 0.966–0.980× | 0.97× | 2.25× | 4 / 4 |
| report-Q9-8 | 1.005× | 0.995× | 1.000× | 0.990–1.009× | 0.98× | 1.25× | 0 / 0 |
| report-Q11-8 | 1.027× | 0.968× | 0.980× | 0.963–1.005× | 1.01× | 1.40× | 0 / 0 |
| report-Q14-8 | 0.959× | 0.973× | 0.971× | 0.960–0.971× | 0.97× | 1.68× | 0 / 0 |
| pairs-runs | 0.980× | 1.010× | 1.001× | 0.986–1.004× | 0.98× | 2.19× | 0 / 0 |
| pairs-shuffled | 0.950× | 0.968× | 0.956× | 0.952–0.966× | 0.96× | 1.34× | 0 / 0 |
| pairs-taxi | 0.964× | 0.957× | 0.961× | 0.957–0.964× | 0.96× | 0.55× | 0 / 0 |
| pairs-quantity | 0.979× | 0.943× | 0.972× | 0.941–0.982× | 0.96× | 0.84× | 0 / 0 |
| pairs-regions | 0.987× | 0.992× | 0.990× | 0.979–0.992× | 0.98× | 0.78× | 0 / 0 |
| pairs-engine | 0.971× | 0.964× | 0.971× | 0.964–0.974× | 0.96× | 1.71× | 0 / 0 |
| pairs-counter | 0.961× | 0.985× | 0.970× | 0.959–0.985× | 0.95× | 1.94× | 0 / 0 |
| pairs-refresh | 0.941× | 0.992× | 0.966× | 0.956–0.976× | 0.96× | 1.31× | 0 / 0 |
| distinct-wide | 0.745× | 1.042× | 0.975× | 0.957–1.010× | 0.92× | 1.70× | 0 / 0 |
| distinct-sparse | 1.022× | 1.050× | 1.034× | 1.026–1.045× | 1.00× | 1.11× | 0 / 0 |
| distinct-hot | 0.950× | 0.983× | 0.972× | 0.968–0.979× | 0.96× | 1.92× | 0 / 0 |
| users8 | 0.961× | 1.074× | 1.032× | 1.013–1.042× | 1.00× | 2.44× | 0 / 0 |
| distinct-one | 0.998× | 0.953× | 0.974× | 0.961–0.979× | 0.99× | 1.17× | 0 / 0 |
| report-Q15-8 | 0.985× | 1.020× | 1.010× | 0.996–1.015× | 1.00× | 1.20× | 0 / 0 |

[carry48-a](carry48-a.csv) · [carry48-b](carry48-b.csv)
