## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 15 to 24 in A and 13 to 18 in B.

The 3 included queries from the expanded panel and the 20 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| share-one | Panel cases | 1.009× | 2.07× | 0.995× | 2.06× | 1/3 |
| share-one | Other inputs | 1.007× | 1.11× | 1.000× | 1.24× | 8/20 |
| share-groups | Panel cases | 0.997× | 2.11× | 1.015× | 2.10× | 1/3 |
| share-groups | Other inputs | 1.006× | 1.12× | 1.013× | 1.25× | 5/20 |
| share-soon | Panel cases | 0.987× | 2.00× | 0.994× | 2.05× | 0/3 |
| share-soon | Other inputs | 1.003× | 1.11× | 1.013× | 1.25× | 5/20 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### share-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.050× | 0.963× | 0.979× | 0.964–0.996× | 1.00× | 2.28× | 2 / 4 |
| Q15 engine and phrase ranking | 1.030× | 1.099× | 1.043× | 1.031–1.065× | 1.03× | 1.64× | 0 / 0 |
| Q11 distinct users by model | 0.970× | 1.056× | 1.006× | 0.992–1.023× | 1.01× | 2.38× | 0 / 0 |
| report-Q14-8 | 1.060× | 1.047× | 1.060× | 1.060–1.061× | 0.98× | 1.79× | 0 / 0 |
| report-Q15-8 | 1.108× | 1.087× | 1.105× | 1.068–1.111× | 1.00× | 1.32× | 0 / 0 |
| report-Q11-8 | 1.000× | 1.010× | 1.003× | 0.996–1.009× | 0.99× | 1.39× | 0 / 0 |
| mix-high | 1.042× | 0.995× | 0.999× | 0.997–1.010× | 1.02× | 0.72× | 0 / 0 |
| mix-dense | 1.016× | 0.990× | 0.999× | 0.994–1.009× | 1.00× | 0.54× | 0 / 0 |
| mix-low | 1.018× | 1.002× | 1.011× | 1.007–1.020× | 1.02× | 0.70× | 0 / 0 |
| mix-long | 1.006× | 1.012× | 1.012× | 0.987–1.025× | 1.01× | 1.03× | 0 / 0 |
| mix-many | 0.981× | 0.996× | 0.993× | 0.979–0.999× | 0.98× | 0.66× | 0 / 0 |
| mix-both | 0.999× | 0.989× | 0.995× | 0.984–1.000× | 1.00× | 0.66× | 0 / 0 |
| composite-sparse | 0.978× | 1.028× | 0.984× | 0.966–1.004× | 0.99× | 1.11× | 0 / 0 |
| composite-one | 0.993× | 0.963× | 0.982× | 0.975–0.987× | 1.00× | 0.95× | 0 / 0 |
| composite-hot | 0.996× | 0.939× | 0.977× | 0.954–0.983× | 0.98× | 1.25× | 0 / 0 |
| composite-wide | 1.072× | 1.012× | 1.020× | 1.001–1.044× | 1.05× | 0.74× | 0 / 0 |
| distinct-one | 0.981× | 0.987× | 0.982× | 0.979–0.983× | 0.99× | 1.22× | 0 / 0 |
| distinct-wide | 0.903× | 1.033× | 0.966× | 0.926–1.017× | 0.99× | 1.65× | 0 / 0 |
| distinct-hot | 0.963× | 1.040× | 1.020× | 1.009–1.029× | 1.00× | 2.07× | 0 / 0 |
| distinct-sparse | 1.040× | 1.028× | 1.040× | 1.004–1.056× | 1.04× | 1.13× | 0 / 0 |
| users8 | 0.991× | 1.014× | 1.005× | 1.003–1.005× | 0.97× | 2.57× | 0 / 0 |
| phrases8 | 0.922× | 0.993× | 0.985× | 0.981–0.988× | 1.00× | 1.26× | 0 / 0 |
| top8 | 1.009× | 1.003× | 1.004× | 1.003–1.012× | 1.00× | 1.33× | 0 / 0 |

### share-groups

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.983× | 0.972× | 0.975× | 0.970–0.977× | 0.98× | 2.28× | 2 / 4 |
| Q15 engine and phrase ranking | 1.036× | 1.001× | 1.020× | 1.013–1.032× | 1.02× | 1.74× | 0 / 0 |
| Q11 distinct users by model | 0.997× | 0.993× | 0.997× | 0.985–1.002× | 1.00× | 2.36× | 0 / 0 |
| report-Q14-8 | 1.118× | 1.104× | 1.110× | 1.109–1.113× | 1.00× | 1.87× | 0 / 0 |
| report-Q15-8 | 1.077× | 1.085× | 1.081× | 1.073–1.085× | 0.99× | 1.33× | 0 / 0 |
| report-Q11-8 | 0.999× | 1.003× | 1.003× | 0.989–1.008× | 0.98× | 1.42× | 0 / 0 |
| mix-high | 1.041× | 1.037× | 1.037× | 1.032–1.040× | 1.03× | 0.74× | 0 / 0 |
| mix-dense | 0.986× | 0.982× | 0.982× | 0.976–0.996× | 1.00× | 0.54× | 0 / 0 |
| mix-low | 0.998× | 0.997× | 0.998× | 0.988–1.005× | 0.99× | 0.68× | 0 / 0 |
| mix-long | 1.000× | 0.993× | 0.996× | 0.977–1.006× | 1.00× | 1.00× | 0 / 0 |
| mix-many | 0.996× | 0.991× | 0.994× | 0.990–0.996× | 0.99× | 0.66× | 0 / 0 |
| mix-both | 0.982× | 0.999× | 0.985× | 0.981–0.988× | 1.01× | 0.66× | 0 / 0 |
| composite-sparse | 0.990× | 1.039× | 1.010× | 0.995–1.016× | 1.00× | 1.12× | 0 / 0 |
| composite-one | 0.986× | 0.999× | 0.992× | 0.989–0.992× | 1.01× | 0.97× | 0 / 0 |
| composite-hot | 0.975× | 0.981× | 0.979× | 0.975–0.984× | 0.97× | 1.23× | 0 / 0 |
| composite-wide | 1.048× | 1.028× | 1.028× | 1.019–1.031× | 1.02× | 0.72× | 0 / 0 |
| distinct-one | 0.985× | 1.017× | 0.993× | 0.993–0.996× | 1.00× | 1.30× | 0 / 0 |
| distinct-wide | 1.007× | 1.030× | 1.030× | 0.974–1.040× | 1.04× | 1.94× | 0 / 0 |
| distinct-hot | 0.997× | 0.999× | 0.999× | 0.997–1.022× | 0.99× | 2.07× | 0 / 0 |
| distinct-sparse | 0.931× | 0.973× | 0.960× | 0.951–0.981× | 0.98× | 1.09× | 0 / 0 |
| users8 | 0.934× | 1.002× | 0.973× | 0.971–0.983× | 0.99× | 2.53× | 0 / 0 |
| phrases8 | 0.986× | 0.993× | 0.990× | 0.988–0.993× | 1.00× | 1.29× | 0 / 0 |
| top8 | 0.996× | 0.992× | 0.995× | 0.989–0.997× | 0.98× | 1.27× | 0 / 0 |

### share-soon

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.965× | 0.981× | 0.972× | 0.965–0.985× | 0.96× | 2.22× | 2 / 4 |
| Q15 engine and phrase ranking | 1.019× | 0.970× | 1.001× | 0.959–1.044× | 0.99× | 1.55× | 0 / 0 |
| Q11 distinct users by model | 0.989× | 0.989× | 0.989× | 0.983–0.991× | 0.99× | 2.31× | 0 / 0 |
| report-Q14-8 | 1.106× | 1.055× | 1.090× | 1.074–1.120× | 0.98× | 1.86× | 0 / 0 |
| report-Q15-8 | 1.107× | 1.039× | 1.093× | 1.068–1.115× | 1.01× | 1.37× | 0 / 0 |
| report-Q11-8 | 0.979× | 1.026× | 1.001× | 0.983–1.006× | 0.98× | 1.40× | 0 / 0 |
| mix-high | 1.018× | 0.987× | 0.998× | 0.988–1.001× | 1.00× | 0.72× | 0 / 0 |
| mix-dense | 0.990× | 1.022× | 0.994× | 0.989–1.013× | 0.99× | 0.54× | 0 / 0 |
| mix-low | 1.000× | 1.004× | 1.003× | 1.001–1.008× | 1.01× | 0.69× | 0 / 0 |
| mix-long | 0.996× | 0.999× | 0.996× | 0.981–1.017× | 1.02× | 0.96× | 0 / 0 |
| mix-many | 0.996× | 0.970× | 0.995× | 0.983–0.995× | 1.00× | 0.66× | 0 / 0 |
| mix-both | 0.997× | 1.006× | 1.002× | 0.999–1.007× | 1.00× | 0.65× | 0 / 0 |
| composite-sparse | 1.010× | 1.018× | 1.015× | 0.988–1.021× | 1.00× | 1.12× | 0 / 0 |
| composite-one | 1.035× | 1.004× | 1.006× | 1.003–1.016× | 1.01× | 0.98× | 0 / 0 |
| composite-hot | 0.988× | 0.997× | 0.990× | 0.940–1.015× | 0.96× | 1.24× | 0 / 0 |
| composite-wide | 0.958× | 1.042× | 0.981× | 0.962–1.029× | 1.00× | 0.69× | 0 / 0 |
| distinct-one | 1.003× | 1.014× | 1.010× | 1.008–1.016× | 1.00× | 1.26× | 0 / 0 |
| distinct-wide | 0.967× | 0.908× | 0.939× | 0.909–0.955× | 0.97× | 1.85× | 0 / 0 |
| distinct-hot | 0.959× | 1.054× | 1.034× | 0.998–1.040× | 0.99× | 2.03× | 0 / 0 |
| distinct-sparse | 0.971× | 0.961× | 0.963× | 0.960–0.964× | 0.98× | 1.08× | 0 / 0 |
| users8 | 0.994× | 0.988× | 0.988× | 0.966–1.015× | 0.98× | 2.49× | 0 / 0 |
| phrases8 | 0.962× | 0.988× | 0.984× | 0.975–0.985× | 1.00× | 1.30× | 0 / 0 |
| top8 | 0.973× | 1.004× | 0.995× | 0.991–1.000× | 0.99× | 1.29× | 0 / 0 |

[share48-a](share48-a.csv) · [share48-b](share48-b.csv)
