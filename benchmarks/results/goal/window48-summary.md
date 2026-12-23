## Withdrawn · Paired diagnostics against v47 and DuckDB

Two candidates failed an address check. These timings are retained for
diagnosis only. See the [withdrawal and reproduction](window48-withdrawn.md).

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 9 to 37 in A and 21 to 34 in B.

The 3 included queries from the expanded panel and the 20 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| active-cache | Panel cases | 1.006× | 2.23× | 1.016× | 2.31× | 1/3 |
| active-cache | Other inputs | 1.068× | 1.46× | 1.111× | 1.18× | 9/20 |
| active-page | Panel cases | 0.996× | 2.20× | 0.950× | 2.16× | 1/3 |
| active-page | Other inputs | 1.037× | 1.44× | 1.034× | 1.10× | 4/20 |
| active-probe | Panel cases | 1.015× | 2.18× | 0.980× | 2.23× | 2/3 |
| active-probe | Other inputs | 1.045× | 1.44× | 1.069× | 1.14× | 6/20 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### active-cache

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.025× | 1.073× | 1.046× | 1.043–1.077× | 1.03× | 2.09× | 0 / 0 |
| Q11 distinct users by model | 0.997× | 0.950× | 0.984× | 0.971–0.994× | 0.98× | 2.35× | 0 / 0 |
| Q14 distinct users by phrase | 1.047× | 0.974× | 0.988× | 0.962–1.037× | 0.99× | 2.26× | 1 / 6 |
| report-Q9-8 | 1.002× | 1.006× | 1.006× | 0.999–1.008× | 1.02× | 1.27× | 0 / 0 |
| report-Q11-8 | 0.986× | 1.000× | 0.989× | 0.978–0.995× | 1.00× | 1.39× | 0 / 0 |
| report-Q14-8 | 0.990× | 1.014× | 0.995× | 0.991–1.007× | 1.00× | 1.67× | 0 / 0 |
| pairs-runs | 1.001× | 0.946× | 0.986× | 0.974–1.000× | 1.01× | 2.16× | 0 / 0 |
| pairs-shuffled | 1.123× | 1.100× | 1.121× | 1.103–1.125× | 1.12× | 1.48× | 0 / 0 |
| pairs-taxi | 2.007× | 1.944× | 1.978× | 1.952–2.013× | 1.91× | 1.15× | 0 / 0 |
| pairs-quantity | 0.934× | 0.970× | 0.944× | 0.935–0.966× | 0.95× | 0.95× | 0 / 0 |
| pairs-regions | 1.177× | 1.179× | 1.179× | 1.155–1.201× | 1.16× | 0.96× | 0 / 0 |
| pairs-engine | 0.895× | 1.078× | 1.022× | 0.967–1.037× | 1.04× | 1.86× | 0 / 0 |
| pairs-counter | 0.997× | 1.028× | 1.023× | 1.012–1.025× | 1.02× | 2.06× | 0 / 0 |
| pairs-refresh | 1.315× | 1.234× | 1.257× | 1.222–1.285× | 1.25× | 1.71× | 0 / 0 |
| distinct-wide | 1.075× | 0.994× | 1.062× | 1.036–1.078× | 1.01× | 1.69× | 0 / 0 |
| distinct-sparse | 1.019× | 1.050× | 1.039× | 1.025–1.048× | 1.01× | 1.09× | 0 / 0 |
| distinct-hot | 1.034× | 1.072× | 1.038× | 1.029–1.048× | 1.04× | 2.10× | 0 / 0 |
| users8 | 1.015× | 0.987× | 0.992× | 0.984–1.014× | 0.98× | 2.61× | 0 / 0 |
| distinct-one | 1.026× | 0.985× | 1.009× | 1.003–1.012× | 1.00× | 1.25× | 0 / 0 |
| report-Q15-8 | 0.984× | 0.998× | 0.990× | 0.988–0.999× | 0.98× | 1.28× | 0 / 0 |
| degree-single | 1.065× | 1.003× | 1.040× | 1.024–1.052× | 1.01× | 1.07× | 0 / 0 |
| degree-common | 1.071× | 1.004× | 1.042× | 1.007–1.091× | 1.02× | 1.43× | 0 / 0 |
| degree-unique | 0.944× | 0.968× | 0.956× | 0.954–0.961× | 0.94× | 1.20× | 0 / 0 |

### active-page

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.033× | 1.091× | 1.036× | 1.029–1.043× | 1.04× | 2.08× | 0 / 2 |
| Q11 distinct users by model | 0.975× | 1.008× | 0.985× | 0.945–1.007× | 0.98× | 2.28× | 0 / 0 |
| Q14 distinct users by phrase | 0.992× | 0.962× | 0.968× | 0.937–1.035× | 0.98× | 2.24× | 1 / 3 |
| report-Q9-8 | 0.999× | 1.044× | 1.004× | 1.003–1.010× | 1.03× | 1.32× | 0 / 0 |
| report-Q11-8 | 0.969× | 0.993× | 0.982× | 0.966–0.993× | 0.99× | 1.39× | 0 / 0 |
| report-Q14-8 | 0.991× | 0.990× | 0.991× | 0.986–0.994× | 1.00× | 1.69× | 0 / 0 |
| pairs-runs | 0.926× | 0.953× | 0.933× | 0.928–0.938× | 0.94× | 2.02× | 0 / 0 |
| pairs-shuffled | 1.024× | 1.022× | 1.022× | 1.022–1.025× | 1.01× | 1.39× | 0 / 0 |
| pairs-taxi | 1.746× | 1.933× | 1.808× | 1.753–1.858× | 1.79× | 1.04× | 0 / 0 |
| pairs-quantity | 0.906× | 0.885× | 0.906× | 0.894–0.908× | 0.91× | 0.91× | 0 / 0 |
| pairs-regions | 1.175× | 1.196× | 1.188× | 1.181–1.199× | 1.17× | 0.97× | 0 / 0 |
| pairs-engine | 0.994× | 1.037× | 1.016× | 1.006–1.039× | 1.02× | 1.85× | 0 / 0 |
| pairs-counter | 0.986× | 1.016× | 0.998× | 0.991–0.999× | 1.01× | 2.06× | 0 / 0 |
| pairs-refresh | 1.304× | 1.308× | 1.308× | 1.296–1.314× | 1.31× | 1.74× | 0 / 0 |
| distinct-wide | 1.028× | 0.854× | 0.997× | 0.984–1.003× | 0.97× | 1.83× | 0 / 0 |
| distinct-sparse | 0.990× | 1.003× | 0.991× | 0.988–0.997× | 1.00× | 1.09× | 0 / 0 |
| distinct-hot | 0.972× | 0.837× | 0.966× | 0.941–0.971× | 0.99× | 1.88× | 0 / 0 |
| users8 | 0.986× | 0.932× | 0.953× | 0.940–0.989× | 1.00× | 2.68× | 0 / 0 |
| distinct-one | 0.994× | 0.972× | 0.989× | 0.974–1.001× | 0.99× | 1.20× | 0 / 0 |
| report-Q15-8 | 1.002× | 0.985× | 0.995× | 0.985–1.003× | 1.01× | 1.28× | 0 / 0 |
| degree-single | 0.982× | 1.022× | 1.015× | 1.006–1.024× | 1.00× | 1.02× | 0 / 0 |
| degree-common | 0.977× | 0.969× | 0.971× | 0.970–0.971× | 0.98× | 1.36× | 0 / 0 |
| degree-unique | 0.983× | 1.015× | 0.983× | 0.982–0.993× | 0.98× | 1.25× | 0 / 0 |

### active-probe

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.027× | 1.078× | 1.048× | 1.018–1.061× | 1.05× | 1.92× | 0 / 1 |
| Q11 distinct users by model | 0.984× | 0.924× | 0.958× | 0.928–0.991× | 0.96× | 2.35× | 0 / 0 |
| Q14 distinct users by phrase | 1.041× | 1.042× | 1.041× | 1.035–1.050× | 1.05× | 2.28× | 1 / 4 |
| report-Q9-8 | 1.015× | 1.019× | 1.015× | 1.005–1.020× | 1.03× | 1.34× | 0 / 0 |
| report-Q11-8 | 1.008× | 0.980× | 0.985× | 0.976–0.987× | 1.00× | 1.40× | 0 / 0 |
| report-Q14-8 | 0.987× | 0.954× | 0.987× | 0.963–0.994× | 0.95× | 1.64× | 0 / 0 |
| pairs-runs | 0.938× | 0.954× | 0.944× | 0.938–0.960× | 0.96× | 2.04× | 0 / 0 |
| pairs-shuffled | 0.986× | 1.022× | 0.988× | 0.985–1.001× | 1.00× | 1.33× | 0 / 0 |
| pairs-taxi | 1.780× | 1.923× | 1.869× | 1.852–1.905× | 1.86× | 1.03× | 0 / 0 |
| pairs-quantity | 0.926× | 0.998× | 0.982× | 0.964–0.996× | 0.98× | 0.99× | 0 / 0 |
| pairs-regions | 1.142× | 1.147× | 1.143× | 1.137–1.149× | 1.14× | 0.93× | 0 / 0 |
| pairs-engine | 1.024× | 1.026× | 1.026× | 1.017–1.031× | 1.02× | 1.87× | 0 / 0 |
| pairs-counter | 0.969× | 1.020× | 1.005× | 0.998–1.011× | 1.01× | 2.02× | 0 / 0 |
| pairs-refresh | 1.296× | 1.169× | 1.226× | 1.172–1.265× | 1.21× | 1.56× | 0 / 0 |
| distinct-wide | 1.037× | 0.998× | 1.032× | 0.958–1.039× | 0.98× | 1.78× | 0 / 0 |
| distinct-sparse | 0.971× | 1.052× | 0.991× | 0.969–1.050× | 1.02× | 1.11× | 0 / 0 |
| distinct-hot | 1.020× | 1.045× | 1.032× | 1.013–1.045× | 1.03× | 2.03× | 0 / 0 |
| users8 | 1.000× | 0.961× | 0.994× | 0.977–1.001× | 0.97× | 2.67× | 0 / 0 |
| distinct-one | 1.007× | 0.993× | 1.004× | 1.001–1.005× | 1.00× | 1.21× | 0 / 0 |
| report-Q15-8 | 0.981× | 1.010× | 0.985× | 0.983–0.992× | 1.01× | 1.29× | 0 / 0 |
| degree-single | 0.987× | 1.056× | 1.018× | 0.988–1.041× | 0.99× | 1.03× | 0 / 0 |
| degree-common | 0.989× | 0.954× | 0.969× | 0.950–0.998× | 0.97× | 1.41× | 0 / 0 |
| degree-unique | 0.969× | 0.956× | 0.966× | 0.945–0.970× | 0.96× | 1.24× | 0 / 0 |

[window48-a](window48-a.csv) · [window48-b](window48-b.csv)
