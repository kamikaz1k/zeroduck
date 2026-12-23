## Paired diagnostics against v46 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 28 to 44 in A and 28 to 60 in B.

The 6 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| gap-index | Panel cases | 0.995× | 1.83× | 0.960× | 1.75× | 1/6 |
| gap-index | Other inputs | 0.992× | 1.18× | 0.991× | 0.95× | 4/14 |
| gap-fast | Panel cases | 0.984× | 1.81× | 0.961× | 1.75× | 2/6 |
| gap-fast | Other inputs | 0.994× | 1.18× | 1.008× | 0.97× | 2/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### gap-index

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.994× | 0.942× | 0.971× | 0.949–1.013× | 0.98× | 1.60× | 0 / 0 |
| Q13 phrase ranking | 0.979× | 1.064× | 1.029× | 1.007–1.064× | 1.00× | 1.52× | 0 / 0 |
| Q14 distinct users by phrase | 0.900× | 0.975× | 0.945× | 0.933–0.951× | 0.94× | 1.90× | 1 / 1 |
| Q15 engine and phrase ranking | 1.015× | 1.045× | 1.020× | 1.015–1.027× | 1.03× | 1.58× | 0 / 0 |
| Q37 URL ranking | 0.985× | 0.999× | 0.999× | 0.986–1.009× | 1.00× | 2.00× | 0 / 0 |
| Q38 Title ranking | 1.027× | 0.983× | 1.007× | 0.995–1.027× | 1.01× | 2.57× | 0 / 0 |
| phrases8 | 0.999× | 0.979× | 0.985× | 0.979–0.995× | 0.98× | 1.32× | 0 / 0 |
| top8 | 1.055× | 0.970× | 1.008× | 0.984–1.051× | 1.00× | 1.28× | 0 / 0 |
| exact-URL-8 | 0.976× | 0.990× | 0.990× | 0.963–1.003× | 1.01× | 1.33× | 0 / 0 |
| exact-Title-8 | 1.057× | 1.055× | 1.057× | 1.050–1.063× | 1.08× | 1.58× | 0 / 0 |
| exact-Referer-8 | 0.989× | 1.022× | 0.998× | 0.989–1.010× | 1.01× | 1.41× | 0 / 0 |
| short-be3-group | 0.718× | 0.965× | 0.936× | 0.923–0.955× | 0.97× | 1.38× | 0 / 0 |
| short-be7-group | 1.246× | 1.010× | 1.113× | 1.067–1.137× | 1.00× | 1.47× | 0 / 0 |
| self-hot-group | 0.985× | 0.963× | 0.963× | 0.961–0.976× | 0.97× | 1.63× | 0 / 0 |
| self-many-group | 1.003× | 1.006× | 1.004× | 0.994–1.012× | 1.00× | 0.91× | 0 / 0 |
| self-spread-group | 1.090× | 1.006× | 1.011× | 1.007–1.073× | 1.02× | 1.51× | 0 / 0 |
| self-many-exact | 0.968× | 1.008× | 0.993× | 0.974–1.001× | 1.00× | 1.28× | 0 / 0 |
| short-collisions-exact | 0.926× | 1.013× | 0.974× | 0.952–0.997× | 0.99× | 0.94× | 0 / 0 |
| large-8-exact | 0.909× | 0.942× | 0.909× | 0.886–0.937× | 0.88× | 0.60× | 0 / 0 |
| large-17-group | 0.949× | 0.968× | 0.968× | 0.943–0.984× | 0.98× | 0.60× | 0 / 0 |

### gap-fast

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.992× | 0.893× | 0.921× | 0.904–0.935× | 0.90× | 1.53× | 0 / 0 |
| Q13 phrase ranking | 1.003× | 1.049× | 1.047× | 1.013–1.089× | 1.02× | 1.58× | 0 / 0 |
| Q14 distinct users by phrase | 0.919× | 0.883× | 0.919× | 0.865–0.927× | 0.91× | 1.99× | 1 / 2 |
| Q15 engine and phrase ranking | 0.976× | 0.995× | 0.995× | 0.940–1.002× | 0.99× | 1.44× | 0 / 0 |
| Q37 URL ranking | 1.001× | 1.007× | 1.005× | 0.970–1.029× | 1.02× | 2.00× | 0 / 0 |
| Q38 Title ranking | 1.057× | 0.999× | 1.023× | 1.018–1.039× | 1.01× | 2.54× | 0 / 0 |
| phrases8 | 0.980× | 0.975× | 0.976× | 0.975–0.980× | 1.00× | 1.34× | 0 / 0 |
| top8 | 1.087× | 0.991× | 1.009× | 1.003–1.073× | 1.03× | 1.34× | 0 / 0 |
| exact-URL-8 | 0.926× | 1.033× | 0.969× | 0.949–1.005× | 1.03× | 1.27× | 0 / 0 |
| exact-Title-8 | 0.931× | 0.904× | 0.921× | 0.912–0.931× | 0.93× | 1.35× | 0 / 0 |
| exact-Referer-8 | 0.993× | 1.016× | 1.011× | 0.993–1.014× | 1.03× | 1.39× | 0 / 0 |
| short-be3-group | 1.027× | 0.996× | 0.996× | 0.987–1.014× | 0.99× | 1.50× | 0 / 0 |
| short-be7-group | 1.106× | 1.036× | 1.056× | 1.043–1.115× | 1.01× | 1.53× | 0 / 0 |
| self-hot-group | 0.969× | 0.981× | 0.979× | 0.977–0.981× | 0.99× | 1.60× | 0 / 0 |
| self-many-group | 0.964× | 1.018× | 1.002× | 0.986–1.011× | 1.01× | 0.91× | 0 / 0 |
| self-spread-group | 0.984× | 1.048× | 1.039× | 1.012–1.070× | 1.03× | 1.54× | 0 / 0 |
| self-many-exact | 0.919× | 0.997× | 0.988× | 0.924–0.994× | 1.00× | 1.24× | 0 / 0 |
| short-collisions-exact | 1.037× | 0.992× | 1.016× | 0.992–1.033× | 1.00× | 0.97× | 0 / 0 |
| large-8-exact | 0.955× | 0.809× | 0.924× | 0.808–0.955× | 0.90× | 0.60× | 0 / 0 |
| large-17-group | 1.068× | 1.025× | 1.038× | 0.999–1.091× | 1.07× | 0.61× | 0 / 0 |

[gap47-a](gap47-a.csv) · [gap47-b](gap47-b.csv)
