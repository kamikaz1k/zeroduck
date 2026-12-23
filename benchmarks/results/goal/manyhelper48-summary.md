## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 19 in A and 14 to 25 in B.

The 3 included queries from the expanded panel and the 15 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Panel cases | 1.027× | 2.02× | 1.046× | 1.92× | 2/3 |
| direct-index-next | Other inputs | 0.990× | 1.33× | 1.055× | 1.11× | 3/15 |
| direct-lend | Panel cases | 1.040× | 2.02× | 1.065× | 1.96× | 2/3 |
| direct-lend | Other inputs | 1.027× | 1.39× | 1.120× | 1.18× | 4/15 |
| direct-pages | Panel cases | 1.010× | 2.02× | 1.023× | 1.88× | 1/3 |
| direct-pages | Other inputs | 1.032× | 1.40× | 1.139× | 1.20× | 8/15 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.005× | 1.065× | 1.060× | 1.052–1.069× | 1.06× | 1.72× | 4 / 2 |
| Q15 engine and phrase ranking | 1.069× | 1.028× | 1.036× | 1.025–1.042× | 1.04× | 1.62× | 6 / 2 |
| Q5 distinct users | 0.979× | 1.002× | 0.985× | 0.981–0.998× | 0.99× | 2.94× | 0 / 0 |
| phrases8 | 0.992× | 0.988× | 0.991× | 0.984–0.993× | 1.00× | 1.34× | 0 / 0 |
| exact-URL-8 | 0.954× | 1.034× | 0.998× | 0.992–1.009× | 1.00× | 1.31× | 0 / 0 |
| exact-Title-8 | 0.992× | 0.869× | 0.973× | 0.960–0.982× | 0.99× | 1.41× | 0 / 0 |
| exact-Referer-8 | 1.063× | 0.968× | 0.991× | 0.982–1.028× | 0.99× | 1.39× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.989× | 1.064× | 1.035× | 1.026–1.061× | 1.02× | 4.15× | 0 / 0 |
| exact-SearchPhrase-8 | 0.986× | 0.995× | 0.989× | 0.988–0.991× | 0.99× | 1.26× | 0 / 0 |
| self-many-exact | 0.926× | 0.967× | 0.948× | 0.943–0.974× | 0.96× | 1.27× | 0 / 0 |
| self-hot-exact | 0.922× | 0.933× | 0.927× | 0.926–0.930× | 0.91× | 1.82× | 0 / 0 |
| self-spread-exact | 0.928× | 0.937× | 0.934× | 0.923–0.936× | 0.91× | 1.86× | 0 / 0 |
| short-variable-exact | 0.972× | 1.035× | 0.994× | 0.977–1.009× | 0.99× | 1.15× | 0 / 0 |
| short-collisions-exact | 1.040× | 1.010× | 1.026× | 1.020–1.028× | 1.00× | 1.12× | 0 / 0 |
| equal-none-border-exact | 0.955× | 0.923× | 0.943× | 0.938–0.946× | 0.94× | 1.13× | 0 / 0 |
| equal-snappy-longer-exact | 1.011× | 1.012× | 1.012× | 1.005–1.017× | 0.99× | 1.37× | 0 / 0 |
| large-4-exact | 1.019× | 0.998× | 1.004× | 0.988–1.042× | 1.01× | 0.80× | 0 / 0 |
| large-17-exact | 1.153× | 1.047× | 1.103× | 1.089–1.129× | 1.12× | 0.60× | 0 / 0 |

### direct-lend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.048× | 1.106× | 1.088× | 1.059–1.119× | 1.09× | 1.67× | 4 / 0 |
| Q15 engine and phrase ranking | 1.108× | 1.008× | 1.033× | 1.028–1.072× | 1.04× | 1.66× | 6 / 5 |
| Q5 distinct users | 0.970× | 1.025× | 1.000× | 0.982–1.003× | 1.00× | 2.98× | 0 / 0 |
| phrases8 | 1.127× | 1.136× | 1.136× | 1.108–1.147× | 0.97× | 1.50× | 0 / 0 |
| exact-URL-8 | 1.120× | 1.067× | 1.095× | 1.082–1.131× | 1.00× | 1.47× | 0 / 0 |
| exact-Title-8 | 1.085× | 0.976× | 1.052× | 1.021–1.068× | 0.95× | 1.49× | 0 / 0 |
| exact-Referer-8 | 0.989× | 1.059× | 1.048× | 0.992–1.048× | 0.93× | 1.49× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.965× | 1.062× | 0.985× | 0.962–1.041× | 0.98× | 3.97× | 0 / 0 |
| exact-SearchPhrase-8 | 1.118× | 1.124× | 1.118× | 1.110–1.137× | 0.97× | 1.39× | 0 / 0 |
| self-many-exact | 0.969× | 0.960× | 0.966× | 0.961–0.972× | 0.97× | 1.30× | 0 / 0 |
| self-hot-exact | 0.925× | 0.939× | 0.936× | 0.934–0.938× | 0.91× | 1.85× | 0 / 0 |
| self-spread-exact | 0.915× | 0.919× | 0.919× | 0.913–0.923× | 0.90× | 1.88× | 0 / 0 |
| short-variable-exact | 0.968× | 1.049× | 1.029× | 0.991–1.042× | 1.05× | 1.20× | 0 / 0 |
| short-collisions-exact | 1.000× | 0.999× | 0.999× | 0.997–1.002× | 1.00× | 1.16× | 0 / 0 |
| equal-none-border-exact | 0.980× | 0.969× | 0.980× | 0.939–0.999× | 0.97× | 1.15× | 0 / 0 |
| equal-snappy-longer-exact | 1.019× | 0.987× | 0.999× | 0.989–1.003× | 1.01× | 1.38× | 0 / 0 |
| large-4-exact | 0.985× | 1.059× | 1.003× | 1.000–1.010× | 1.00× | 0.78× | 0 / 0 |
| large-17-exact | 1.200× | 1.182× | 1.185× | 1.181–1.191× | 1.21× | 0.65× | 0 / 0 |

### direct-pages

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.089× | 1.035× | 1.062× | 1.050–1.098× | 1.06× | 1.68× | 4 / 1 |
| Q15 engine and phrase ranking | 0.972× | 1.038× | 1.003× | 0.985–1.011× | 1.01× | 1.63× | 6 / 2 |
| Q5 distinct users | 0.968× | 0.944× | 0.968× | 0.949–0.978× | 0.98× | 3.02× | 0 / 0 |
| phrases8 | 1.119× | 1.082× | 1.111× | 1.103–1.125× | 0.97× | 1.48× | 0 / 0 |
| exact-URL-8 | 1.066× | 1.133× | 1.105× | 1.082–1.125× | 0.96× | 1.48× | 0 / 0 |
| exact-Title-8 | 1.054× | 1.022× | 1.047× | 1.027–1.051× | 0.91× | 1.53× | 0 / 0 |
| exact-Referer-8 | 1.086× | 1.101× | 1.094× | 1.084–1.101× | 0.95× | 1.49× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.978× | 1.031× | 1.004× | 1.000–1.010× | 1.00× | 4.09× | 0 / 0 |
| exact-SearchPhrase-8 | 1.110× | 1.145× | 1.116× | 1.105–1.133× | 0.96× | 1.39× | 0 / 0 |
| self-many-exact | 0.953× | 0.964× | 0.958× | 0.955–0.968× | 0.97× | 1.27× | 0 / 0 |
| self-hot-exact | 0.932× | 0.937× | 0.933× | 0.933–0.934× | 0.91× | 1.84× | 0 / 0 |
| self-spread-exact | 0.925× | 0.924× | 0.925× | 0.914–0.928× | 0.90× | 1.87× | 0 / 0 |
| short-variable-exact | 0.982× | 1.033× | 1.010× | 1.006–1.016× | 1.00× | 1.21× | 0 / 0 |
| short-collisions-exact | 1.037× | 0.997× | 1.007× | 0.999–1.019× | 0.99× | 1.13× | 0 / 0 |
| equal-none-border-exact | 0.992× | 0.965× | 0.984× | 0.975–0.990× | 0.96× | 1.19× | 0 / 0 |
| equal-snappy-longer-exact | 1.003× | 1.021× | 1.014× | 1.011–1.019× | 0.99× | 1.38× | 0 / 0 |
| large-4-exact | 1.013× | 1.036× | 1.021× | 1.012–1.034× | 1.01× | 0.80× | 0 / 0 |
| large-17-exact | 1.190× | 1.179× | 1.183× | 1.179–1.186× | 1.20× | 0.67× | 0 / 0 |

[manyhelper48-a](manyhelper48-a.csv) · [manyhelper48-b](manyhelper48-b.csv)
