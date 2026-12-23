## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 12 to 16 in A and 12 to 16 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| active-cache | Panel cases | 0.999× | 2.20× | 0.993× | 2.23× | 0/3 |
| active-cache | Other inputs | 1.074× | 1.50× | 1.038× | 1.09× | 7/17 |
| active-span | Panel cases | 1.012× | 2.23× | 1.003× | 2.25× | 1/3 |
| active-span | Other inputs | 1.067× | 1.51× | 1.061× | 1.12× | 7/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### active-cache

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.928× | 1.002× | 0.990× | 0.963–0.995× | 0.97× | 1.88× | 0 / 0 |
| Q11 distinct users by model | 1.015× | 0.984× | 1.015× | 0.981–1.032× | 1.01× | 2.54× | 0 / 0 |
| Q14 distinct users by phrase | 0.959× | 1.012× | 0.992× | 0.967–1.012× | 0.99× | 2.22× | 0 / 0 |
| report-Q9-8 | 0.990× | 0.982× | 0.982× | 0.982–0.982× | 0.99× | 1.29× | 0 / 0 |
| report-Q11-8 | 0.976× | 1.013× | 0.998× | 0.985–1.013× | 0.98× | 1.44× | 0 / 0 |
| report-Q14-8 | 0.993× | 1.004× | 0.997× | 0.994–0.999× | 0.99× | 1.61× | 0 / 0 |
| pairs-runs | 1.031× | 1.034× | 1.031× | 1.021–1.044× | 1.02× | 2.27× | 0 / 0 |
| pairs-shuffled | 1.098× | 1.123× | 1.109× | 1.101–1.118× | 1.10× | 1.55× | 0 / 0 |
| pairs-taxi | 1.933× | 1.948× | 1.939× | 1.924–1.960× | 1.88× | 1.18× | 0 / 0 |
| pairs-quantity | 0.972× | 0.942× | 0.951× | 0.941–0.983× | 0.97× | 0.86× | 0 / 0 |
| pairs-regions | 1.134× | 1.156× | 1.143× | 1.133–1.149× | 1.15× | 0.92× | 0 / 0 |
| pairs-engine | 1.085× | 1.060× | 1.075× | 1.072–1.078× | 1.05× | 1.92× | 0 / 0 |
| pairs-counter | 0.951× | 1.005× | 0.999× | 0.986–1.001× | 1.00× | 1.96× | 0 / 0 |
| pairs-refresh | 1.266× | 1.295× | 1.290× | 1.283–1.295× | 1.25× | 1.82× | 0 / 0 |
| distinct-wide | 1.002× | 0.933× | 0.998× | 0.974–1.002× | 0.99× | 1.94× | 0 / 0 |
| distinct-sparse | 1.043× | 1.038× | 1.039× | 1.037–1.044× | 1.00× | 1.13× | 0 / 0 |
| distinct-hot | 0.997× | 1.027× | 1.019× | 1.009–1.031× | 1.03× | 1.97× | 0 / 0 |
| users8 | 0.997× | 0.969× | 0.992× | 0.969–0.997× | 0.97× | 2.54× | 0 / 0 |
| distinct-one | 1.000× | 0.995× | 0.995× | 0.985–1.003× | 0.99× | 1.17× | 0 / 0 |
| report-Q15-8 | 0.948× | 0.996× | 0.983× | 0.974–0.990× | 0.99× | 1.20× | 0 / 0 |

### active-span

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.949× | 1.015× | 1.004× | 0.992–1.015× | 1.00× | 1.93× | 0 / 0 |
| Q11 distinct users by model | 0.968× | 1.008× | 0.969× | 0.953–1.020× | 1.00× | 2.47× | 0 / 0 |
| Q14 distinct users by phrase | 1.060× | 1.066× | 1.066× | 1.044–1.082× | 1.09× | 2.32× | 0 / 0 |
| report-Q9-8 | 1.002× | 1.001× | 1.001× | 0.993–1.008× | 1.00× | 1.29× | 0 / 0 |
| report-Q11-8 | 1.024× | 0.955× | 0.969× | 0.955–0.971× | 0.97× | 1.43× | 0 / 0 |
| report-Q14-8 | 0.999× | 0.996× | 0.997× | 0.995–0.999× | 0.99× | 1.63× | 0 / 0 |
| pairs-runs | 0.982× | 0.997× | 0.994× | 0.981–1.001× | 0.98× | 2.21× | 0 / 0 |
| pairs-shuffled | 1.117× | 1.053× | 1.095× | 1.088–1.109× | 1.09× | 1.55× | 0 / 0 |
| pairs-taxi | 1.887× | 2.109× | 1.968× | 1.944–2.096× | 1.89× | 1.15× | 0 / 0 |
| pairs-quantity | 0.952× | 0.901× | 0.935× | 0.923–0.964× | 0.94× | 0.93× | 0 / 0 |
| pairs-regions | 1.122× | 1.191× | 1.157× | 1.130–1.170× | 1.15× | 0.95× | 0 / 0 |
| pairs-engine | 1.068× | 1.049× | 1.058× | 1.051–1.068× | 1.05× | 1.90× | 0 / 0 |
| pairs-counter | 0.963× | 1.000× | 0.985× | 0.977–0.991× | 0.97× | 1.91× | 0 / 0 |
| pairs-refresh | 1.200× | 1.301× | 1.288× | 1.234–1.301× | 1.24× | 1.81× | 0 / 0 |
| distinct-wide | 0.992× | 0.984× | 0.984× | 0.978–0.998× | 1.00× | 1.94× | 0 / 0 |
| distinct-sparse | 0.961× | 1.072× | 0.981× | 0.961–1.014× | 0.98× | 1.09× | 0 / 0 |
| distinct-hot | 1.022× | 1.004× | 1.014× | 1.004–1.022× | 1.01× | 1.94× | 0 / 0 |
| users8 | 1.014× | 0.993× | 0.997× | 0.990–1.016× | 0.98× | 2.60× | 0 / 0 |
| distinct-one | 0.991× | 1.048× | 1.032× | 1.024–1.048× | 1.02× | 1.20× | 0 / 0 |
| report-Q15-8 | 0.969× | 1.010× | 0.998× | 0.994–1.001× | 1.00× | 1.24× | 0 / 0 |

[active48-a](active48-a.csv) · [active48-b](active48-b.csv)
