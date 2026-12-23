## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 9 to 13 in A and 9 to 29 in B.

The 4 included queries from the expanded panel and the 16 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| first-measure | Panel cases | 0.992× | 2.11× | 0.969× | 2.44× | 1/4 |
| first-measure | Other inputs | 1.011× | 1.19× | 1.008× | 1.06× | 3/16 |
| first-late | Panel cases | 0.992× | 2.19× | 0.951× | 2.40× | 0/4 |
| first-late | Other inputs | 1.005× | 1.18× | 1.008× | 1.06× | 5/16 |
| first-guide | Panel cases | 1.013× | 2.17× | 0.975× | 2.46× | 1/4 |
| first-guide | Other inputs | 1.005× | 1.19× | 1.006× | 1.05× | 6/16 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### first-measure

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.976× | 0.940× | 0.968× | 0.956–0.979× | 0.95× | 2.20× | 5 / 4 |
| Q11 distinct users by model | 0.981× | 1.010× | 0.985× | 0.980–0.990× | 0.97× | 2.24× | 0 / 0 |
| Q9 distinct users by region | 1.015× | 1.013× | 1.015× | 1.002–1.023× | 1.01× | 1.91× | 0 / 0 |
| report-Q14-8 | 1.019× | 1.040× | 1.026× | 1.018–1.037× | 1.06× | 1.74× | 0 / 0 |
| report-Q11-8 | 0.987× | 0.947× | 0.972× | 0.965–0.986× | 0.97× | 1.40× | 0 / 0 |
| report-Q9-8 | 0.997× | 0.972× | 0.995× | 0.992–0.997× | 0.99× | 1.30× | 0 / 0 |
| degree-single | 1.256× | 1.169× | 1.201× | 1.194–1.256× | 1.18× | 1.17× | 0 / 0 |
| degree-paired | 0.955× | 1.021× | 1.009× | 1.003–1.013× | 0.96× | 1.16× | 0 / 0 |
| degree-unique | 1.024× | 0.976× | 1.010× | 0.985–1.016× | 0.98× | 1.22× | 0 / 0 |
| degree-common | 1.035× | 0.972× | 1.034× | 1.032–1.038× | 1.06× | 1.41× | 0 / 0 |
| distinct-one | 1.053× | 1.032× | 1.045× | 1.040–1.051× | 1.06× | 1.27× | 0 / 0 |
| distinct-sparse | 0.972× | 1.003× | 0.992× | 0.961–0.993× | 1.01× | 1.13× | 0 / 0 |
| distinct-hot | 1.020× | 0.957× | 0.991× | 0.979–1.018× | 0.97× | 1.95× | 0 / 0 |
| distinct-wide | 0.871× | 1.066× | 0.960× | 0.957–0.963× | 0.95× | 1.78× | 0 / 0 |
| pairs-taxi | 1.002× | 0.937× | 0.983× | 0.952–1.000× | 0.98× | 0.56× | 0 / 0 |
| pairs-shuffled | 0.987× | 0.974× | 0.986× | 0.981–0.988× | 0.98× | 1.32× | 0 / 0 |
| mix-high | 0.987× | 1.015× | 1.008× | 0.992–1.016× | 0.98× | 0.71× | 0 / 0 |
| mix-low | 1.002× | 0.961× | 0.977× | 0.971–1.006× | 0.98× | 0.72× | 0 / 0 |
| report-Q15-8 | 1.007× | 0.999× | 1.006× | 1.001–1.013× | 1.01× | 1.23× | 0 / 0 |
| Q37 URL ranking | 0.981× | 1.013× | 1.000× | 0.982–1.010× | 1.00× | 2.12× | 0 / 0 |

### first-late

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.971× | 0.905× | 0.944× | 0.895–0.956× | 0.97× | 2.45× | 5 / 5 |
| Q11 distinct users by model | 0.992× | 0.999× | 0.997× | 0.996–0.999× | 0.99× | 2.26× | 0 / 0 |
| Q9 distinct users by region | 1.038× | 0.943× | 1.032× | 1.027–1.039× | 1.03× | 1.94× | 0 / 0 |
| report-Q14-8 | 1.032× | 1.058× | 1.039× | 1.036–1.046× | 1.05× | 1.74× | 0 / 0 |
| report-Q11-8 | 1.009× | 0.973× | 0.975× | 0.971–0.978× | 0.98× | 1.40× | 0 / 0 |
| report-Q9-8 | 1.000× | 0.993× | 1.000× | 0.985–1.001× | 1.00× | 1.30× | 0 / 0 |
| degree-single | 1.197× | 1.117× | 1.146× | 1.127–1.152× | 1.14× | 1.13× | 0 / 0 |
| degree-paired | 1.096× | 0.953× | 0.999× | 0.986–1.008× | 0.99× | 1.13× | 0 / 0 |
| degree-unique | 1.022× | 0.947× | 0.982× | 0.956–0.985× | 0.97× | 1.17× | 0 / 0 |
| degree-common | 0.963× | 0.977× | 0.963× | 0.936–0.992× | 0.97× | 1.35× | 0 / 0 |
| distinct-one | 1.057× | 1.020× | 1.025× | 1.022–1.051× | 1.03× | 1.24× | 0 / 0 |
| distinct-sparse | 1.013× | 0.964× | 0.987× | 0.967–1.013× | 0.99× | 1.14× | 0 / 0 |
| distinct-hot | 0.981× | 0.959× | 0.968× | 0.962–0.982× | 0.98× | 1.92× | 0 / 0 |
| distinct-wide | 0.966× | 0.897× | 0.960× | 0.909–0.970× | 0.96× | 1.84× | 0 / 0 |
| pairs-taxi | 1.019× | 1.014× | 1.019× | 1.003–1.025× | 1.01× | 0.59× | 0 / 0 |
| pairs-shuffled | 0.990× | 1.112× | 1.004× | 1.003–1.010× | 1.00× | 1.36× | 0 / 0 |
| mix-high | 0.986× | 1.049× | 1.017× | 1.002–1.039× | 0.99× | 0.68× | 0 / 0 |
| mix-low | 1.007× | 1.013× | 1.012× | 0.999–1.021× | 1.00× | 0.70× | 0 / 0 |
| report-Q15-8 | 0.995× | 1.028× | 1.002× | 0.994–1.018× | 0.99× | 1.24× | 0 / 0 |
| Q37 URL ranking | 0.986× | 1.011× | 0.996× | 0.991–1.004× | 1.00× | 2.12× | 0 / 0 |

### first-guide

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.015× | 0.869× | 0.995× | 0.933–1.021× | 0.98× | 2.30× | 5 / 5 |
| Q11 distinct users by model | 0.991× | 0.998× | 0.995× | 0.994–0.995× | 0.98× | 2.27× | 0 / 0 |
| Q9 distinct users by region | 1.030× | 1.102× | 1.061× | 1.040–1.062× | 1.07× | 1.99× | 0 / 0 |
| report-Q14-8 | 1.039× | 1.045× | 1.039× | 1.017–1.051× | 1.05× | 1.75× | 0 / 0 |
| report-Q11-8 | 0.970× | 0.983× | 0.978× | 0.963–0.991× | 1.01× | 1.45× | 0 / 0 |
| report-Q9-8 | 1.007× | 1.003× | 1.005× | 0.992–1.023× | 1.00× | 1.35× | 0 / 0 |
| degree-single | 1.100× | 1.146× | 1.127× | 1.116–1.138× | 1.13× | 1.10× | 0 / 0 |
| degree-paired | 1.016× | 1.064× | 1.037× | 1.006–1.075× | 1.06× | 1.13× | 0 / 0 |
| degree-unique | 0.979× | 0.959× | 0.963× | 0.957–0.993× | 1.01× | 1.22× | 0 / 0 |
| degree-common | 0.988× | 0.915× | 0.948× | 0.924–0.971× | 0.94× | 1.34× | 0 / 0 |
| distinct-one | 1.050× | 1.036× | 1.044× | 1.044–1.048× | 1.03× | 1.29× | 0 / 0 |
| distinct-sparse | 0.991× | 0.964× | 0.975× | 0.970–0.982× | 1.00× | 1.10× | 0 / 0 |
| distinct-hot | 0.995× | 1.002× | 1.002× | 0.987–1.004× | 0.99× | 1.96× | 0 / 0 |
| distinct-wide | 0.988× | 1.017× | 0.993× | 0.987–1.016× | 0.99× | 1.84× | 0 / 0 |
| pairs-taxi | 0.982× | 0.848× | 0.978× | 0.955–0.983× | 0.96× | 0.56× | 0 / 0 |
| pairs-shuffled | 0.983× | 1.128× | 1.007× | 1.001–1.013× | 1.01× | 1.33× | 0 / 0 |
| mix-high | 0.974× | 1.035× | 0.997× | 0.978–1.004× | 1.00× | 0.75× | 0 / 0 |
| mix-low | 1.006× | 0.972× | 0.993× | 0.969–1.002× | 0.98× | 0.69× | 0 / 0 |
| report-Q15-8 | 1.010× | 1.024× | 1.012× | 1.010–1.019× | 1.01× | 1.24× | 0 / 0 |
| Q37 URL ranking | 0.993× | 1.009× | 1.005× | 0.994–1.009× | 1.00× | 2.12× | 0 / 0 |

[late48-a](late48-a.csv) · [late48-b](late48-b.csv)
