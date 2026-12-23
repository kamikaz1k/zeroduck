## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 11 to 20 in A and 18 to 47 in B.

The 5 included queries from the expanded panel and the 16 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| lend-one | Panel cases | 1.014× | 2.18× | 1.042× | 1.95× | 1/5 |
| lend-one | Other inputs | 1.042× | 1.43× | 1.055× | 1.42× | 9/16 |
| lend-pages | Panel cases | 1.017× | 2.21× | 1.056× | 1.97× | 2/5 |
| lend-pages | Other inputs | 1.040× | 1.43× | 1.065× | 1.43× | 7/16 |
| lend-soon | Panel cases | 0.996× | 2.16× | 1.024× | 1.91× | 1/5 |
| lend-soon | Other inputs | 1.040× | 1.43× | 1.067× | 1.43× | 8/16 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### lend-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.037× | 1.090× | 1.058× | 1.051–1.071× | 1.07× | 1.67× | 1 / 3 |
| phrases8 | 1.140× | 1.177× | 1.155× | 1.140–1.164× | 0.99× | 1.48× | 0 / 0 |
| exact-SearchPhrase-8 | 1.152× | 1.165× | 1.156× | 1.154–1.164× | 0.99× | 1.45× | 0 / 1 |
| exact-URL-8 | 1.135× | 1.081× | 1.103× | 1.087–1.135× | 1.00× | 1.47× | 0 / 0 |
| exact-Title-8 | 1.172× | 1.110× | 1.130× | 1.120–1.153× | 1.00× | 1.59× | 0 / 0 |
| exact-Referer-8 | 1.094× | 1.099× | 1.098× | 1.091–1.100× | 1.00× | 1.53× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.974× | 0.964× | 0.969× | 0.952–0.975× | 0.98× | 3.95× | 0 / 0 |
| self-many-exact | 1.029× | 0.947× | 1.007× | 0.995–1.011× | 1.00× | 1.25× | 0 / 0 |
| self-hot-exact | 1.007× | 0.981× | 1.002× | 0.995–1.007× | 1.00× | 2.05× | 0 / 0 |
| short-variable-exact | 1.002× | 1.042× | 1.008× | 1.001–1.021× | 1.00× | 1.13× | 0 / 0 |
| short-collisions-exact | 1.004× | 1.038× | 1.019× | 1.004–1.035× | 1.01× | 1.11× | 0 / 0 |
| equal-none-border-exact | 1.013× | 1.018× | 1.018× | 1.000–1.022× | 1.02× | 1.15× | 0 / 0 |
| equal-snappy-medium-exact | 1.058× | 0.952× | 1.012× | 1.001–1.037× | 1.00× | 1.27× | 0 / 0 |
| equal-snappy-longer-exact | 0.976× | 1.013× | 0.996× | 0.977–1.002× | 1.00× | 1.40× | 0 / 0 |
| large-4-exact | 1.003× | 1.042× | 1.027× | 1.015–1.038× | 1.02× | 0.80× | 0 / 0 |
| Q5 distinct users | 1.005× | 0.977× | 0.982× | 0.972–1.001× | 0.98× | 2.97× | 0 / 0 |
| Q13 phrase ranking | 1.006× | 0.987× | 0.997× | 0.945–1.007× | 0.99× | 1.71× | 0 / 1 |
| Q37 URL ranking | 0.962× | 1.027× | 1.007× | 0.983–1.016× | 1.02× | 2.12× | 0 / 0 |
| Q38 Title ranking | 1.052× | 0.987× | 1.029× | 1.018–1.050× | 1.00× | 2.73× | 0 / 0 |
| report-Q14-8 | 1.010× | 0.985× | 1.008× | 1.006–1.011× | 0.99× | 1.62× | 0 / 0 |
| report-Q15-8 | 0.995× | 0.998× | 0.996× | 0.987–0.999× | 0.99× | 1.18× | 0 / 0 |

### lend-pages

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.004× | 1.090× | 1.062× | 1.033–1.089× | 1.06× | 1.68× | 1 / 4 |
| phrases8 | 1.128× | 1.173× | 1.139× | 1.132–1.147× | 0.99× | 1.48× | 0 / 0 |
| exact-SearchPhrase-8 | 1.148× | 1.148× | 1.148× | 1.144–1.155× | 0.99× | 1.45× | 0 / 0 |
| exact-URL-8 | 1.140× | 1.157× | 1.153× | 1.123–1.165× | 1.01× | 1.49× | 0 / 0 |
| exact-Title-8 | 1.138× | 1.111× | 1.126× | 1.086–1.141× | 0.99× | 1.59× | 0 / 0 |
| exact-Referer-8 | 1.074× | 1.100× | 1.082× | 1.076–1.090× | 0.98× | 1.47× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.016× | 0.996× | 0.996× | 0.987–1.029× | 1.00× | 4.17× | 0 / 0 |
| self-many-exact | 1.025× | 0.956× | 1.012× | 0.989–1.022× | 1.03× | 1.31× | 0 / 0 |
| self-hot-exact | 1.000× | 0.983× | 0.998× | 0.998–0.999× | 1.00× | 2.07× | 0 / 0 |
| short-variable-exact | 0.986× | 1.050× | 1.023× | 1.014–1.042× | 0.99× | 1.18× | 0 / 0 |
| short-collisions-exact | 1.022× | 1.014× | 1.022× | 1.008–1.027× | 1.00× | 1.10× | 0 / 0 |
| equal-none-border-exact | 1.023× | 1.028× | 1.028× | 1.016–1.036× | 1.00× | 1.16× | 0 / 0 |
| equal-snappy-medium-exact | 1.036× | 0.921× | 0.966× | 0.964–0.988× | 0.99× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 1.003× | 0.998× | 1.002× | 0.985–1.013× | 0.99× | 1.40× | 0 / 0 |
| large-4-exact | 0.991× | 0.992× | 0.991× | 0.990–0.992× | 1.00× | 0.77× | 0 / 0 |
| Q5 distinct users | 0.997× | 0.957× | 0.989× | 0.986–0.994× | 0.99× | 2.93× | 0 / 0 |
| Q13 phrase ranking | 1.074× | 1.018× | 1.028× | 1.026–1.057× | 1.03× | 1.84× | 0 / 1 |
| Q37 URL ranking | 1.003× | 0.987× | 0.999× | 0.994–1.004× | 1.00× | 2.14× | 0 / 0 |
| Q38 Title ranking | 1.034× | 0.993× | 1.008× | 1.003–1.036× | 1.00× | 2.71× | 0 / 0 |
| report-Q14-8 | 1.001× | 0.996× | 1.001× | 0.998–1.004× | 1.00× | 1.62× | 0 / 0 |
| report-Q15-8 | 0.999× | 0.974× | 0.990× | 0.984–0.991× | 1.00× | 1.20× | 0 / 0 |

### lend-soon

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.944× | 1.090× | 1.024× | 0.987–1.047× | 1.01× | 1.63× | 1 / 2 |
| phrases8 | 1.132× | 1.153× | 1.151× | 1.141–1.154× | 0.99× | 1.49× | 0 / 0 |
| exact-SearchPhrase-8 | 1.157× | 1.154× | 1.155× | 1.151–1.160× | 0.99× | 1.48× | 0 / 0 |
| exact-URL-8 | 1.143× | 1.125× | 1.137× | 1.123–1.152× | 1.00× | 1.51× | 0 / 0 |
| exact-Title-8 | 1.152× | 1.104× | 1.127× | 1.110–1.138× | 0.98× | 1.55× | 0 / 0 |
| exact-Referer-8 | 1.101× | 1.082× | 1.098× | 1.083–1.105× | 0.96× | 1.43× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.955× | 1.056× | 0.993× | 0.965–1.007× | 1.02× | 4.17× | 0 / 0 |
| self-many-exact | 1.013× | 1.001× | 1.013× | 0.972–1.019× | 1.01× | 1.28× | 0 / 0 |
| self-hot-exact | 0.997× | 1.000× | 0.999× | 0.995–1.003× | 1.00× | 2.09× | 0 / 0 |
| short-variable-exact | 0.994× | 1.024× | 1.001× | 0.994–1.007× | 1.01× | 1.15× | 0 / 0 |
| short-collisions-exact | 1.004× | 1.018× | 1.004× | 0.997–1.011× | 1.00× | 1.12× | 0 / 0 |
| equal-none-border-exact | 0.995× | 0.980× | 0.983× | 0.973–1.013× | 0.98× | 1.11× | 0 / 0 |
| equal-snappy-medium-exact | 1.003× | 0.995× | 0.996× | 0.993–0.997× | 0.99× | 1.21× | 0 / 0 |
| equal-snappy-longer-exact | 1.000× | 0.996× | 0.999× | 0.997–1.002× | 0.99× | 1.41× | 0 / 0 |
| large-4-exact | 1.001× | 1.027× | 1.008× | 1.001–1.009× | 1.00× | 0.77× | 0 / 0 |
| Q5 distinct users | 0.979× | 0.969× | 0.969× | 0.964–0.989× | 0.98× | 2.95× | 0 / 0 |
| Q13 phrase ranking | 1.001× | 1.019× | 1.019× | 0.971–1.034× | 1.02× | 1.78× | 0 / 1 |
| Q37 URL ranking | 0.979× | 0.994× | 0.986× | 0.984–0.991× | 1.00× | 2.12× | 0 / 0 |
| Q38 Title ranking | 0.985× | 0.993× | 0.986× | 0.980–0.991× | 1.01× | 2.60× | 0 / 0 |
| report-Q14-8 | 0.986× | 1.026× | 0.999× | 0.990–1.007× | 0.99× | 1.63× | 0 / 0 |
| report-Q15-8 | 1.009× | 0.998× | 1.006× | 0.997–1.008× | 1.01× | 1.18× | 0 / 0 |

[lend48-a](lend48-a.csv) · [lend48-b](lend48-b.csv)
