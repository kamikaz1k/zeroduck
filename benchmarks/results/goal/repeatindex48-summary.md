## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 15 to 21 in A and 14 to 27 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| reduce-index | Panel cases | 1.070× | 2.27× | 1.084× | 2.33× | 3/3 |
| reduce-index | Other inputs | 1.037× | 1.43× | 0.959× | 0.99× | 8/17 |
| reduce-offset | Panel cases | 1.017× | 2.29× | 1.047× | 2.25× | 0/3 |
| reduce-offset | Other inputs | 1.016× | 1.43× | 1.016× | 1.05× | 12/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### reduce-index

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.096× | 1.044× | 1.065× | 1.044–1.084× | 1.04× | 2.07× | 0 / 0 |
| Q11 distinct users by model | 1.037× | 1.081× | 1.037× | 1.008–1.069× | 1.05× | 2.51× | 1 / 0 |
| Q14 distinct users by phrase | 1.110× | 1.123× | 1.110× | 1.057–1.131× | 1.13× | 2.24× | 5 / 4 |
| report-Q9-8 | 1.012× | 1.031× | 1.031× | 1.029–1.054× | 1.00× | 1.44× | 0 / 0 |
| report-Q11-8 | 1.094× | 1.067× | 1.091× | 1.017–1.130× | 1.01× | 1.45× | 0 / 0 |
| report-Q14-8 | 1.001× | 0.990× | 0.991× | 0.984–1.012× | 1.00× | 1.70× | 0 / 0 |
| pairs-runs | 1.041× | 1.070× | 1.054× | 1.049–1.063× | 1.04× | 2.32× | 0 / 0 |
| pairs-shuffled | 1.129× | 1.074× | 1.105× | 1.082–1.124× | 1.08× | 1.49× | 0 / 0 |
| pairs-taxi | 0.948× | 1.001× | 0.990× | 0.948–1.001× | 0.96× | 0.56× | 0 / 0 |
| pairs-quantity | 0.996× | 1.066× | 1.024× | 0.965–1.047× | 1.02× | 0.87× | 0 / 0 |
| pairs-regions | 1.048× | 1.037× | 1.041× | 1.036–1.047× | 1.04× | 0.83× | 0 / 0 |
| pairs-engine | 1.050× | 1.032× | 1.041× | 1.041–1.050× | 1.06× | 1.87× | 0 / 0 |
| pairs-counter | 0.994× | 1.047× | 1.008× | 0.998–1.027× | 1.02× | 1.96× | 0 / 0 |
| pairs-refresh | 1.039× | 0.992× | 1.029× | 1.026–1.033× | 1.04× | 1.43× | 0 / 0 |
| distinct-wide | 0.941× | 1.031× | 1.028× | 1.020–1.032× | 1.04× | 1.82× | 0 / 0 |
| distinct-sparse | 1.037× | 1.085× | 1.085× | 1.049–1.118× | 1.05× | 1.10× | 0 / 0 |
| distinct-hot | 1.085× | 0.987× | 1.059× | 1.025–1.066× | 1.05× | 2.00× | 0 / 0 |
| users8 | 1.031× | 0.987× | 1.012× | 0.987–1.031× | 1.01× | 2.59× | 0 / 0 |
| distinct-one | 1.025× | 1.052× | 1.050× | 1.018–1.052× | 1.02× | 1.27× | 0 / 0 |
| report-Q15-8 | 0.982× | 1.023× | 0.998× | 0.984–1.012× | 1.00× | 1.22× | 0 / 0 |

### reduce-offset

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.988× | 1.157× | 1.076× | 1.014–1.120× | 1.05× | 2.15× | 0 / 0 |
| Q11 distinct users by model | 0.943× | 1.020× | 0.962× | 0.947–0.993× | 0.96× | 2.51× | 1 / 0 |
| Q14 distinct users by phrase | 0.958× | 1.094× | 1.018× | 0.984–1.090× | 1.00× | 2.23× | 5 / 5 |
| report-Q9-8 | 1.168× | 1.013× | 1.018× | 1.015–1.023× | 1.01× | 1.45× | 0 / 0 |
| report-Q11-8 | 1.067× | 1.042× | 1.055× | 1.039–1.079× | 1.03× | 1.38× | 0 / 0 |
| report-Q14-8 | 1.017× | 0.962× | 0.982× | 0.972–0.987× | 0.99× | 1.71× | 0 / 0 |
| pairs-runs | 1.059× | 1.036× | 1.040× | 1.038–1.044× | 1.04× | 2.28× | 0 / 0 |
| pairs-shuffled | 1.080× | 1.056× | 1.073× | 1.069–1.087× | 1.06× | 1.44× | 0 / 0 |
| pairs-taxi | 1.053× | 0.855× | 0.961× | 0.903–1.001× | 0.95× | 0.57× | 0 / 0 |
| pairs-quantity | 1.004× | 1.055× | 1.012× | 1.000–1.055× | 1.00× | 0.96× | 0 / 0 |
| pairs-regions | 1.003× | 1.000× | 1.003× | 0.996–1.012× | 0.99× | 0.81× | 0 / 0 |
| pairs-engine | 1.019× | 1.023× | 1.019× | 1.013–1.029× | 1.03× | 1.84× | 0 / 0 |
| pairs-counter | 1.008× | 1.053× | 1.022× | 1.018–1.034× | 1.02× | 1.97× | 0 / 0 |
| pairs-refresh | 1.032× | 1.021× | 1.028× | 1.024–1.032× | 1.03× | 1.49× | 0 / 0 |
| distinct-wide | 1.038× | 1.018× | 1.027× | 1.000–1.052× | 1.03× | 1.95× | 0 / 0 |
| distinct-sparse | 1.054× | 1.062× | 1.054× | 1.024–1.080× | 1.01× | 1.13× | 0 / 0 |
| distinct-hot | 0.991× | 1.023× | 0.991× | 0.991–1.007× | 0.95× | 1.94× | 0 / 0 |
| users8 | 0.982× | 0.960× | 0.966× | 0.961–0.973× | 1.01× | 2.48× | 0 / 0 |
| distinct-one | 1.028× | 1.041× | 1.032× | 1.028–1.034× | 1.00× | 1.27× | 0 / 0 |
| report-Q15-8 | 0.985× | 1.045× | 0.989× | 0.986–0.996× | 1.00× | 1.20× | 0 / 0 |

[repeatindex48-a](repeatindex48-a.csv) · [repeatindex48-b](repeatindex48-b.csv)
