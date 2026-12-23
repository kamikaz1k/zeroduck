## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 12 to 34 in A and 14 to 21 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| reduce-index | Panel cases | 1.052× | 2.23× | 1.039× | 2.45× | 2/3 |
| reduce-index | Other inputs | 1.032× | 1.45× | 1.041× | 1.11× | 10/17 |
| stamp-index | Panel cases | 1.036× | 2.23× | 1.024× | 2.42× | 1/3 |
| stamp-index | Other inputs | 1.026× | 1.43× | 1.029× | 1.09× | 12/17 |
| stamp-clear | Panel cases | 1.017× | 2.20× | 0.974× | 2.30× | 0/3 |
| stamp-clear | Other inputs | 1.025× | 1.44× | 1.025× | 1.09× | 6/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### reduce-index

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.196× | 1.116× | 1.158× | 1.113–1.190× | 1.14× | 2.10× | 0 / 0 |
| Q11 distinct users by model | 1.008× | 1.026× | 1.016× | 1.007–1.025× | 1.01× | 2.29× | 0 / 0 |
| Q14 distinct users by phrase | 1.007× | 0.912× | 0.988× | 0.978–1.004× | 0.97× | 2.31× | 2 / 3 |
| report-Q9-8 | 1.013× | 1.009× | 1.009× | 1.000–1.027× | 1.01× | 1.32× | 0 / 0 |
| report-Q11-8 | 1.011× | 0.979× | 1.010× | 0.992–1.011× | 1.02× | 1.42× | 0 / 0 |
| report-Q14-8 | 1.005× | 0.990× | 0.998× | 0.990–1.007× | 0.99× | 1.66× | 0 / 0 |
| pairs-runs | 1.027× | 1.027× | 1.027× | 1.026–1.028× | 1.01× | 2.27× | 0 / 0 |
| pairs-shuffled | 1.124× | 1.076× | 1.097× | 1.087–1.109× | 1.07× | 1.54× | 0 / 0 |
| pairs-taxi | 1.036× | 1.050× | 1.046× | 1.027–1.048× | 1.02× | 0.60× | 0 / 0 |
| pairs-quantity | 1.054× | 0.933× | 1.034× | 1.013–1.053× | 1.03× | 0.95× | 0 / 0 |
| pairs-regions | 1.062× | 1.060× | 1.061× | 1.058–1.062× | 1.05× | 0.90× | 0 / 0 |
| pairs-engine | 1.050× | 1.079× | 1.062× | 1.049–1.070× | 1.05× | 1.87× | 0 / 0 |
| pairs-counter | 1.031× | 1.021× | 1.028× | 1.027–1.032× | 1.01× | 2.05× | 0 / 0 |
| pairs-refresh | 1.018× | 1.068× | 1.053× | 1.040–1.064× | 1.05× | 1.44× | 0 / 0 |
| distinct-wide | 1.080× | 1.141× | 1.123× | 1.105–1.124× | 1.09× | 1.99× | 0 / 0 |
| distinct-sparse | 0.976× | 1.001× | 0.981× | 0.967–1.019× | 1.01× | 1.13× | 0 / 0 |
| distinct-hot | 1.051× | 1.022× | 1.028× | 1.015–1.040× | 1.04× | 2.05× | 0 / 0 |
| users8 | 1.002× | 0.982× | 0.990× | 0.976–0.997× | 1.00× | 2.55× | 0 / 0 |
| distinct-one | 0.998× | 1.030× | 1.005× | 1.005–1.021× | 1.00× | 1.23× | 0 / 0 |
| report-Q15-8 | 0.997× | 1.004× | 1.003× | 0.991–1.004× | 0.99× | 1.21× | 0 / 0 |

### stamp-index

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.239× | 1.085× | 1.118× | 1.113–1.149× | 1.10× | 2.02× | 0 / 0 |
| Q11 distinct users by model | 1.008× | 0.987× | 1.000× | 0.996–1.006× | 1.00× | 2.27× | 0 / 0 |
| Q14 distinct users by phrase | 0.968× | 1.020× | 0.994× | 0.989–1.018× | 1.00× | 2.42× | 2 / 3 |
| report-Q9-8 | 1.010× | 1.003× | 1.003× | 0.981–1.011× | 0.98× | 1.29× | 0 / 0 |
| report-Q11-8 | 1.073× | 1.059× | 1.068× | 1.062–1.069× | 1.03× | 1.52× | 0 / 0 |
| report-Q14-8 | 0.993× | 0.990× | 0.993× | 0.991–0.996× | 0.97× | 1.61× | 0 / 0 |
| pairs-runs | 1.031× | 1.009× | 1.021× | 1.017–1.030× | 1.01× | 2.25× | 0 / 0 |
| pairs-shuffled | 1.051× | 1.073× | 1.068× | 1.066–1.071× | 1.05× | 1.47× | 0 / 0 |
| pairs-taxi | 1.094× | 0.950× | 1.015× | 1.006–1.055× | 1.00× | 0.59× | 0 / 0 |
| pairs-quantity | 1.028× | 1.015× | 1.023× | 0.998–1.030× | 1.02× | 0.96× | 0 / 0 |
| pairs-regions | 1.055× | 1.062× | 1.058× | 1.054–1.063× | 1.04× | 0.87× | 0 / 0 |
| pairs-engine | 1.051× | 1.036× | 1.039× | 1.037–1.047× | 1.03× | 1.79× | 0 / 0 |
| pairs-counter | 1.014× | 1.009× | 1.013× | 1.011–1.015× | 1.01× | 2.00× | 0 / 0 |
| pairs-refresh | 1.027× | 1.055× | 1.040× | 1.027–1.051× | 1.04× | 1.46× | 0 / 0 |
| distinct-wide | 0.998× | 1.075× | 1.019× | 1.006–1.096× | 1.03× | 1.86× | 0 / 0 |
| distinct-sparse | 1.012× | 1.040× | 1.027× | 1.021–1.034× | 1.00× | 1.16× | 0 / 0 |
| distinct-hot | 1.033× | 1.070× | 1.046× | 1.041–1.048× | 1.00× | 2.06× | 0 / 0 |
| users8 | 1.012× | 1.005× | 1.007× | 1.003–1.018× | 1.01× | 2.57× | 0 / 0 |
| distinct-one | 1.017× | 0.958× | 1.010× | 0.997–1.019× | 1.00× | 1.25× | 0 / 0 |
| report-Q15-8 | 1.001× | 1.000× | 1.001× | 0.996–1.005× | 1.00× | 1.20× | 0 / 0 |

### stamp-clear

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.179× | 0.943× | 1.084× | 1.053–1.115× | 1.08× | 1.96× | 0 / 1 |
| Q11 distinct users by model | 0.969× | 1.003× | 1.002× | 0.996–1.002× | 1.00× | 2.22× | 0 / 0 |
| Q14 distinct users by phrase | 0.968× | 0.970× | 0.969× | 0.954–0.977× | 0.97× | 2.43× | 2 / 5 |
| report-Q9-8 | 0.913× | 1.005× | 0.986× | 0.959–1.005× | 0.98× | 1.30× | 0 / 0 |
| report-Q11-8 | 0.986× | 1.113× | 1.029× | 1.008–1.048× | 1.01× | 1.50× | 0 / 0 |
| report-Q14-8 | 0.995× | 0.990× | 0.991× | 0.982–1.000× | 1.00× | 1.63× | 0 / 0 |
| pairs-runs | 1.024× | 0.994× | 1.011× | 1.006–1.021× | 1.00× | 2.23× | 0 / 0 |
| pairs-shuffled | 1.092× | 1.093× | 1.093× | 1.092–1.096× | 1.06× | 1.51× | 0 / 0 |
| pairs-taxi | 1.046× | 0.983× | 1.030× | 0.994–1.031× | 1.00× | 0.59× | 0 / 0 |
| pairs-quantity | 0.963× | 1.033× | 1.010× | 0.969–1.031× | 1.00× | 0.94× | 0 / 0 |
| pairs-regions | 1.057× | 1.033× | 1.045× | 1.029–1.069× | 1.04× | 0.89× | 0 / 0 |
| pairs-engine | 1.052× | 1.077× | 1.063× | 1.053–1.071× | 1.05× | 1.83× | 0 / 0 |
| pairs-counter | 1.039× | 1.007× | 1.023× | 1.009–1.029× | 1.02× | 2.04× | 0 / 0 |
| pairs-refresh | 0.996× | 1.061× | 1.035× | 1.029–1.050× | 1.03× | 1.45× | 0 / 0 |
| distinct-wide | 1.069× | 1.075× | 1.069× | 1.060–1.078× | 1.04× | 1.93× | 0 / 0 |
| distinct-sparse | 1.030× | 0.989× | 1.011× | 0.993–1.026× | 1.01× | 1.13× | 0 / 0 |
| distinct-hot | 1.042× | 1.055× | 1.053× | 1.051–1.056× | 1.03× | 2.06× | 0 / 0 |
| users8 | 1.007× | 0.967× | 0.986× | 0.965–1.007× | 0.98× | 2.51× | 0 / 0 |
| distinct-one | 0.981× | 0.989× | 0.985× | 0.977–0.993× | 0.98× | 1.22× | 0 / 0 |
| report-Q15-8 | 0.998× | 1.011× | 1.009× | 1.005–1.011× | 0.98× | 1.20× | 0 / 0 |

[stamp48-a](stamp48-a.csv) · [stamp48-b](stamp48-b.csv)
