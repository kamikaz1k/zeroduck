## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 19 in A and 13 to 25 in B.

The 9 included queries from the expanded panel and the 18 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Panel cases | 1.026× | 2.12× | 1.058× | 2.02× | 5/9 |
| direct-index-next | Other inputs | 0.999× | 1.31× | 1.032× | 1.00× | 5/18 |
| lend-fixed | Panel cases | 0.993× | 2.04× | 0.995× | 1.90× | 2/9 |
| lend-fixed | Other inputs | 1.037× | 1.37× | 1.032× | 1.00× | 9/18 |
| direct-lend | Panel cases | 1.060× | 2.14× | 1.090× | 2.08× | 7/9 |
| direct-lend | Other inputs | 1.025× | 1.37× | 1.078× | 1.04× | 9/18 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.045× | 1.098× | 1.057× | 1.046–1.069× | 1.06× | 1.64× | 0 / 0 |
| Q9 distinct users by region | 1.072× | 1.076× | 1.076× | 1.057–1.086× | 1.08× | 2.04× | 0 / 0 |
| Q11 distinct users by model | 0.957× | 0.992× | 0.977× | 0.975–0.979× | 1.00× | 2.46× | 0 / 0 |
| Q14 distinct users by phrase | 1.229× | 1.043× | 1.072× | 1.063–1.142× | 1.10× | 2.51× | 3 / 5 |
| Q15 engine and phrase ranking | 1.015× | 1.035× | 1.034× | 1.020–1.067× | 1.04× | 1.69× | 1 / 3 |
| Q5 distinct users | 0.954× | 0.982× | 0.976× | 0.954–0.983× | 0.98× | 2.83× | 0 / 0 |
| Q13 phrase ranking | 1.068× | 0.995× | 1.038× | 1.001–1.054× | 1.03× | 1.63× | 1 / 0 |
| Q37 URL ranking | 1.015× | 1.018× | 1.015× | 1.005–1.024× | 1.02× | 2.09× | 0 / 0 |
| Q38 Title ranking | 0.997× | 0.982× | 0.990× | 0.988–1.002× | 0.99× | 2.60× | 0 / 0 |
| phrases8 | 0.974× | 0.992× | 0.983× | 0.974–0.996× | 0.98× | 1.28× | 0 / 0 |
| exact-URL-8 | 0.994× | 0.992× | 0.994× | 0.991–0.998× | 0.98× | 1.40× | 0 / 0 |
| exact-Title-8 | 0.955× | 0.980× | 0.973× | 0.948–0.983× | 0.98× | 1.38× | 0 / 0 |
| exact-Referer-8 | 0.975× | 0.929× | 0.960× | 0.956–0.969× | 0.95× | 1.34× | 0 / 1 |
| exact-MobilePhoneModel-8 | 1.004× | 0.996× | 0.996× | 0.988–1.016× | 1.00× | 4.06× | 0 / 0 |
| exact-SearchPhrase-8 | 0.993× | 1.004× | 0.993× | 0.990–0.996× | 1.00× | 1.28× | 0 / 0 |
| self-many-exact | 0.916× | 0.994× | 0.979× | 0.930–0.992× | 0.96× | 1.20× | 0 / 0 |
| self-hot-exact | 0.928× | 0.931× | 0.928× | 0.926–0.931× | 0.91× | 1.86× | 0 / 0 |
| self-spread-exact | 0.939× | 0.958× | 0.945× | 0.942–0.948× | 0.93× | 1.94× | 0 / 0 |
| self-dict-exact | 1.002× | 1.001× | 1.001× | 0.992–1.010× | 1.00× | 2.23× | 0 / 0 |
| short-variable-exact | 1.058× | 1.046× | 1.053× | 1.031–1.070× | 1.02× | 1.17× | 0 / 0 |
| short-collisions-exact | 1.000× | 1.026× | 1.021× | 1.001–1.030× | 1.00× | 1.20× | 0 / 0 |
| equal-none-border-exact | 0.943× | 0.927× | 0.943× | 0.904–0.950× | 0.93× | 1.09× | 0 / 0 |
| equal-snappy-longer-exact | 1.003× | 1.021× | 1.018× | 1.003–1.025× | 1.00× | 1.37× | 0 / 0 |
| large-4-exact | 1.013× | 0.992× | 1.001× | 0.995–1.008× | 0.99× | 0.78× | 0 / 0 |
| large-17-exact | 1.146× | 1.180× | 1.156× | 1.147–1.178× | 1.18× | 0.59× | 0 / 0 |
| pairs-shuffled | 1.074× | 1.036× | 1.054× | 1.041–1.070× | 1.03× | 1.43× | 0 / 0 |
| pairs-taxi | 1.075× | 0.981× | 1.000× | 0.990–1.003× | 0.99× | 0.58× | 0 / 0 |

### lend-fixed

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.003× | 1.084× | 1.019× | 1.010–1.061× | 1.02× | 1.58× | 0 / 0 |
| Q9 distinct users by region | 1.022× | 1.014× | 1.014× | 1.000–1.045× | 1.01× | 1.98× | 0 / 0 |
| Q11 distinct users by model | 0.989× | 1.002× | 0.999× | 0.994–1.003× | 1.01× | 2.48× | 0 / 0 |
| Q14 distinct users by phrase | 1.031× | 0.990× | 0.998× | 0.985–1.015× | 0.98× | 2.19× | 3 / 7 |
| Q15 engine and phrase ranking | 0.989× | 0.987× | 0.987× | 0.975–1.012× | 0.98× | 1.63× | 1 / 1 |
| Q5 distinct users | 0.937× | 1.016× | 0.967× | 0.957–0.986× | 0.96× | 2.74× | 0 / 0 |
| Q13 phrase ranking | 0.959× | 0.957× | 0.957× | 0.931–0.987× | 0.97× | 1.55× | 1 / 0 |
| Q37 URL ranking | 1.000× | 0.974× | 0.995× | 0.993–0.996× | 1.01× | 2.02× | 0 / 0 |
| Q38 Title ranking | 0.990× | 1.017× | 1.002× | 0.982–1.020× | 0.99× | 2.60× | 0 / 0 |
| phrases8 | 1.170× | 1.169× | 1.170× | 1.166–1.172× | 1.00× | 1.50× | 0 / 0 |
| exact-URL-8 | 1.042× | 1.070× | 1.053× | 1.039–1.058× | 0.94× | 1.48× | 0 / 0 |
| exact-Title-8 | 1.097× | 1.105× | 1.103× | 1.095–1.112× | 0.99× | 1.62× | 0 / 0 |
| exact-Referer-8 | 1.078× | 1.087× | 1.087× | 1.086–1.092× | 0.96× | 1.51× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.965× | 1.059× | 1.024× | 1.008–1.033× | 1.02× | 4.20× | 0 / 0 |
| exact-SearchPhrase-8 | 1.125× | 1.194× | 1.161× | 1.139–1.175× | 0.99× | 1.49× | 0 / 0 |
| self-many-exact | 1.008× | 1.030× | 1.020× | 1.000–1.033× | 1.00× | 1.30× | 0 / 0 |
| self-hot-exact | 0.996× | 1.002× | 0.996× | 0.995–1.001× | 1.00× | 1.99× | 0 / 0 |
| self-spread-exact | 1.016× | 1.035× | 1.022× | 1.009–1.035× | 1.03× | 2.09× | 0 / 0 |
| self-dict-exact | 1.011× | 1.022× | 1.016× | 1.007–1.023× | 1.00× | 2.24× | 0 / 0 |
| short-variable-exact | 0.975× | 1.025× | 1.002× | 0.989–1.029× | 1.04× | 1.11× | 0 / 0 |
| short-collisions-exact | 1.049× | 1.030× | 1.045× | 1.043–1.054× | 1.01× | 1.23× | 0 / 0 |
| equal-none-border-exact | 0.971× | 1.018× | 0.994× | 0.973–1.023× | 0.99× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 0.956× | 1.010× | 0.999× | 0.980–1.008× | 0.99× | 1.41× | 0 / 0 |
| large-4-exact | 1.009× | 0.998× | 1.005× | 0.999–1.009× | 1.00× | 0.79× | 0 / 0 |
| large-17-exact | 1.021× | 0.956× | 1.004× | 0.994–1.006× | 1.00× | 0.52× | 0 / 0 |
| pairs-shuffled | 0.977× | 0.992× | 0.985× | 0.973–0.995× | 0.99× | 1.34× | 0 / 0 |
| pairs-taxi | 1.002× | 0.960× | 0.995× | 0.965–1.000× | 0.99× | 0.56× | 0 / 0 |

### direct-lend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.079× | 1.057× | 1.079× | 1.052–1.085× | 1.08× | 1.61× | 0 / 0 |
| Q9 distinct users by region | 1.224× | 1.059× | 1.120× | 1.111–1.136× | 1.12× | 2.15× | 0 / 0 |
| Q11 distinct users by model | 1.034× | 1.023× | 1.027× | 1.014–1.033× | 1.02× | 2.43× | 0 / 0 |
| Q14 distinct users by phrase | 1.153× | 1.143× | 1.143× | 1.142–1.147× | 1.15× | 2.47× | 3 / 3 |
| Q15 engine and phrase ranking | 1.049× | 1.130× | 1.105× | 1.079–1.115× | 1.12× | 1.79× | 1 / 1 |
| Q5 distinct users | 0.990× | 1.001× | 0.998× | 0.993–1.001× | 0.99× | 2.86× | 0 / 0 |
| Q13 phrase ranking | 1.042× | 1.090× | 1.057× | 1.038–1.073× | 1.06× | 1.65× | 1 / 1 |
| Q37 URL ranking | 1.008× | 1.040× | 1.013× | 1.009–1.017× | 1.01× | 2.08× | 0 / 0 |
| Q38 Title ranking | 1.028× | 0.991× | 1.012× | 1.000–1.038× | 1.01× | 2.61× | 0 / 0 |
| phrases8 | 1.151× | 1.169× | 1.159× | 1.153–1.167× | 0.99× | 1.48× | 0 / 0 |
| exact-URL-8 | 1.051× | 1.066× | 1.066× | 1.041–1.090× | 0.93× | 1.50× | 0 / 0 |
| exact-Title-8 | 1.114× | 1.065× | 1.075× | 1.065–1.085× | 0.98× | 1.55× | 0 / 0 |
| exact-Referer-8 | 1.080× | 1.008× | 1.029× | 1.014–1.044× | 0.91× | 1.47× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.975× | 0.986× | 0.981× | 0.972–0.991× | 0.99× | 4.05× | 0 / 0 |
| exact-SearchPhrase-8 | 1.117× | 1.155× | 1.145× | 1.113–1.159× | 0.98× | 1.47× | 0 / 0 |
| self-many-exact | 0.958× | 0.974× | 0.960× | 0.955–0.989× | 0.97× | 1.27× | 0 / 0 |
| self-hot-exact | 0.929× | 0.906× | 0.929× | 0.925–0.930× | 0.91× | 1.86× | 0 / 0 |
| self-spread-exact | 0.949× | 0.937× | 0.947× | 0.927–0.952× | 0.95× | 1.98× | 0 / 0 |
| self-dict-exact | 0.996× | 0.936× | 0.955× | 0.940–0.972× | 0.99× | 2.19× | 0 / 0 |
| short-variable-exact | 1.015× | 1.030× | 1.021× | 1.013–1.038× | 1.01× | 1.13× | 0 / 0 |
| short-collisions-exact | 0.996× | 1.010× | 1.006× | 1.001–1.011× | 1.00× | 1.13× | 0 / 0 |
| equal-none-border-exact | 1.001× | 0.981× | 0.997× | 0.964–1.006× | 1.00× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 0.998× | 0.969× | 0.969× | 0.963–0.999× | 0.98× | 1.40× | 0 / 0 |
| large-4-exact | 1.013× | 1.023× | 1.013× | 1.007–1.052× | 1.01× | 0.80× | 0 / 0 |
| large-17-exact | 1.143× | 1.098× | 1.129× | 1.080–1.130× | 1.14× | 0.60× | 0 / 0 |
| pairs-shuffled | 1.092× | 1.007× | 1.076× | 1.069–1.080× | 1.05× | 1.45× | 0 / 0 |
| pairs-taxi | 1.067× | 0.973× | 1.041× | 1.027–1.051× | 1.02× | 0.60× | 0 / 0 |

[blendhelper48-a](blendhelper48-a.csv) · [blendhelper48-b](blendhelper48-b.csv)
