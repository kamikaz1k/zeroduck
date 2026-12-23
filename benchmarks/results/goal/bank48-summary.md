## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 18 to 134 in A and 17 to 35 in B.

The 6 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| bank-four | Panel cases | 1.009× | 1.99× | 0.989× | 1.96× | 1/6 |
| bank-four | Other inputs | 1.023× | 1.12× | 1.027× | 0.79× | 10/17 |
| bank-peek | Panel cases | 1.015× | 2.05× | 1.035× | 2.05× | 4/6 |
| bank-peek | Other inputs | 1.023× | 1.13× | 1.108× | 0.86× | 8/17 |
| bank-fold | Panel cases | 0.987× | 1.95× | 0.947× | 1.87× | 1/6 |
| bank-fold | Other inputs | 1.037× | 1.14× | 1.133× | 0.87× | 9/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### bank-four

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.036× | 0.949× | 0.984× | 0.928–1.040× | 0.98× | 1.50× | 0 / 0 |
| Q13 phrase ranking | 1.056× | 0.907× | 0.982× | 0.968–0.989× | 0.99× | 1.78× | 0 / 1 |
| Q14 distinct users by phrase | 1.034× | 0.973× | 0.994× | 0.982–1.032× | 0.98× | 2.49× | 2 / 1 |
| Q15 engine and phrase ranking | 1.068× | 1.110× | 1.089× | 1.075–1.099× | 1.08× | 1.69× | 0 / 0 |
| phrases8 | 1.036× | 1.013× | 1.027× | 1.020–1.027× | 1.03× | 1.39× | 0 / 0 |
| top8 | 0.979× | 1.122× | 1.038× | 1.016–1.055× | 1.00× | 1.43× | 0 / 0 |
| report-Q14-8 | 1.043× | 1.048× | 1.046× | 1.039–1.076× | 1.05× | 1.82× | 0 / 0 |
| report-Q15-8 | 1.002× | 1.113× | 1.032× | 1.013–1.058× | 1.01× | 1.31× | 0 / 0 |
| Q37 URL ranking | 1.070× | 0.965× | 1.010× | 0.992–1.027× | 1.00× | 2.06× | 0 / 0 |
| Q38 Title ranking | 0.985× | 1.019× | 1.001× | 0.986–1.012× | 1.01× | 2.65× | 0 / 0 |
| exact-Title-8 | 0.942× | 1.036× | 0.955× | 0.940–1.007× | 0.97× | 1.36× | 0 / 0 |
| exact-URL-8 | 1.024× | 0.934× | 0.997× | 0.990–1.006× | 0.98× | 1.48× | 0 / 0 |
| exact-Referer-8 | 0.969× | 1.033× | 1.008× | 1.000–1.073× | 1.00× | 1.47× | 0 / 0 |
| self-many-exact | 1.050× | 1.041× | 1.048× | 1.045–1.051× | 1.03× | 1.33× | 0 / 0 |
| self-hot-group | 1.017× | 1.013× | 1.017× | 1.011–1.019× | 1.01× | 1.47× | 0 / 0 |
| self-many-group | 1.062× | 1.012× | 1.015× | 1.011–1.035× | 1.01× | 0.92× | 0 / 0 |
| self-spread-group | 1.016× | 1.017× | 1.016× | 1.012–1.025× | 1.01× | 1.48× | 0 / 0 |
| short-collisions-exact | 0.974× | 1.031× | 1.007× | 0.982–1.023× | 0.98× | 0.96× | 0 / 0 |
| short-be7-group | 0.969× | 0.970× | 0.969× | 0.963–0.977× | 1.02× | 1.42× | 0 / 0 |
| large-4-exact | 1.008× | 1.090× | 1.044× | 1.026–1.067× | 1.04× | 0.81× | 0 / 0 |
| large-8-exact | 1.103× | 1.100× | 1.101× | 1.093–1.108× | 1.09× | 0.64× | 0 / 0 |
| large-17-group | 1.082× | 0.930× | 1.026× | 0.974–1.066× | 1.03× | 0.65× | 0 / 0 |
| large-27-exact | 1.019× | 1.144× | 1.054× | 1.041–1.093× | 1.06× | 0.43× | 0 / 0 |

### bank-peek

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.017× | 1.029× | 1.027× | 0.998–1.042× | 1.04× | 1.65× | 0 / 0 |
| Q13 phrase ranking | 1.039× | 1.066× | 1.051× | 1.041–1.056× | 1.05× | 1.87× | 0 / 0 |
| Q14 distinct users by phrase | 0.934× | 0.947× | 0.947× | 0.919–0.956× | 0.95× | 2.53× | 2 / 2 |
| Q15 engine and phrase ranking | 1.097× | 1.066× | 1.066× | 1.064–1.088× | 1.07× | 1.73× | 0 / 0 |
| phrases8 | 1.037× | 0.966× | 1.022× | 1.008–1.040× | 1.02× | 1.39× | 0 / 0 |
| top8 | 1.013× | 1.051× | 1.025× | 1.019–1.038× | 1.04× | 1.39× | 0 / 0 |
| report-Q14-8 | 0.987× | 1.018× | 0.993× | 0.991–1.000× | 1.00× | 1.68× | 0 / 0 |
| report-Q15-8 | 0.932× | 0.967× | 0.951× | 0.920–0.960× | 1.00× | 1.25× | 0 / 0 |
| Q37 URL ranking | 1.024× | 1.000× | 1.007× | 1.003–1.017× | 1.01× | 2.11× | 0 / 0 |
| Q38 Title ranking | 0.996× | 0.989× | 0.993× | 0.989–0.996× | 1.00× | 2.59× | 0 / 0 |
| exact-Title-8 | 0.959× | 0.959× | 0.959× | 0.951–0.966× | 0.92× | 1.41× | 0 / 0 |
| exact-URL-8 | 1.022× | 0.963× | 0.982× | 0.924–0.996× | 1.00× | 1.43× | 0 / 0 |
| exact-Referer-8 | 0.959× | 0.985× | 0.963× | 0.952–1.010× | 0.98× | 1.32× | 0 / 0 |
| self-many-exact | 1.032× | 1.033× | 1.033× | 1.021–1.043× | 1.02× | 1.30× | 0 / 0 |
| self-hot-group | 1.040× | 1.000× | 1.019× | 1.014–1.023× | 1.02× | 1.54× | 0 / 0 |
| self-many-group | 1.110× | 1.001× | 1.018× | 1.002–1.048× | 1.04× | 0.97× | 0 / 0 |
| self-spread-group | 1.015× | 1.016× | 1.015× | 1.006–1.023× | 1.02× | 1.49× | 0 / 0 |
| short-collisions-exact | 1.007× | 1.060× | 1.011× | 1.009–1.019× | 0.97× | 0.96× | 0 / 0 |
| short-be7-group | 0.983× | 0.987× | 0.983× | 0.969–1.006× | 1.01× | 1.44× | 0 / 0 |
| large-4-exact | 0.970× | 0.998× | 0.986× | 0.979–1.008× | 1.02× | 0.78× | 0 / 0 |
| large-8-exact | 1.130× | 1.179× | 1.151× | 1.141–1.176× | 1.15× | 0.70× | 0 / 0 |
| large-17-group | 1.214× | 1.164× | 1.166× | 1.164–1.182× | 1.19× | 0.78× | 0 / 0 |
| large-27-exact | 1.175× | 1.113× | 1.146× | 1.143–1.155× | 1.16× | 0.44× | 0 / 0 |

### bank-fold

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.947× | 1.027× | 1.027× | 1.020–1.037× | 1.03× | 1.54× | 0 / 0 |
| Q13 phrase ranking | 0.898× | 0.978× | 0.964× | 0.922–0.991× | 0.97× | 1.82× | 0 / 0 |
| Q14 distinct users by phrase | 0.955× | 0.905× | 0.911× | 0.896–0.917× | 0.91× | 2.25× | 2 / 3 |
| Q15 engine and phrase ranking | 1.005× | 0.993× | 1.005× | 0.971–1.024× | 1.00× | 1.59× | 0 / 0 |
| phrases8 | 1.011× | 1.007× | 1.011× | 1.000–1.018× | 1.00× | 1.35× | 0 / 0 |
| top8 | 1.021× | 1.137× | 1.039× | 1.030–1.043× | 1.04× | 1.46× | 0 / 0 |
| report-Q14-8 | 0.965× | 1.040× | 0.998× | 0.956–1.033× | 0.99× | 1.70× | 0 / 0 |
| report-Q15-8 | 0.986× | 1.028× | 1.001× | 0.998–1.010× | 1.00× | 1.26× | 0 / 0 |
| Q37 URL ranking | 1.029× | 0.986× | 1.007× | 0.996–1.018× | 1.01× | 2.06× | 0 / 0 |
| Q38 Title ranking | 1.017× | 1.001× | 1.011× | 1.010–1.017× | 1.00× | 2.64× | 0 / 0 |
| exact-Title-8 | 0.989× | 1.077× | 1.016× | 1.007–1.035× | 1.03× | 1.48× | 0 / 0 |
| exact-URL-8 | 1.016× | 0.994× | 1.000× | 0.982–1.009× | 1.00× | 1.53× | 0 / 0 |
| exact-Referer-8 | 0.982× | 0.950× | 0.969× | 0.943–0.984× | 0.96× | 1.36× | 0 / 0 |
| self-many-exact | 1.018× | 1.027× | 1.023× | 1.020–1.023× | 1.01× | 1.29× | 0 / 0 |
| self-hot-group | 1.016× | 1.004× | 1.006× | 1.004–1.011× | 1.02× | 1.54× | 0 / 0 |
| self-many-group | 1.047× | 0.973× | 1.036× | 1.030–1.052× | 1.03× | 0.94× | 0 / 0 |
| self-spread-group | 1.023× | 0.993× | 1.011× | 1.003–1.019× | 1.00× | 1.46× | 0 / 0 |
| short-collisions-exact | 1.053× | 1.015× | 1.032× | 1.024–1.034× | 1.01× | 1.00× | 0 / 0 |
| short-be7-group | 0.942× | 1.005× | 0.977× | 0.964–0.993× | 0.99× | 1.42× | 0 / 0 |
| large-4-exact | 1.009× | 1.014× | 1.011× | 1.002–1.022× | 1.01× | 0.78× | 0 / 0 |
| large-8-exact | 1.057× | 1.147× | 1.103× | 1.093–1.116× | 1.10× | 0.66× | 0 / 0 |
| large-17-group | 1.239× | 1.170× | 1.189× | 1.167–1.236× | 1.19× | 0.77× | 0 / 0 |
| large-27-exact | 1.206× | 1.254× | 1.252× | 1.157–1.303× | 1.24× | 0.45× | 0 / 0 |

[bank48-a](bank48-a.csv) · [bank48-b](bank48-b.csv)
