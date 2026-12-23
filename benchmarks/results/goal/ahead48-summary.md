## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 39 in A and 14 to 20 in B.

The 6 included queries from the expanded panel and the 15 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| ahead-next | Panel cases | 1.046× | 2.00× | 1.064× | 2.04× | 3/6 |
| ahead-next | Other inputs | 1.007× | 1.08× | 1.074× | 0.79× | 7/15 |
| ahead-two | Panel cases | 1.055× | 2.03× | 1.034× | 1.99× | 5/6 |
| ahead-two | Other inputs | 1.025× | 1.10× | 1.120× | 0.83× | 8/15 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### ahead-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.995× | 1.100× | 1.063× | 1.043–1.085× | 1.06× | 1.68× | 0 / 0 |
| Q13 phrase ranking | 0.983× | 1.074× | 1.070× | 1.062–1.090× | 1.07× | 1.56× | 1 / 0 |
| Q14 distinct users by phrase | 1.028× | 1.082× | 1.046× | 1.025–1.179× | 1.05× | 2.34× | 0 / 1 |
| Q15 engine and phrase ranking | 1.025× | 1.059× | 1.035× | 1.017–1.069× | 1.03× | 1.77× | 0 / 0 |
| phrases8 | 1.010× | 1.023× | 1.018× | 0.996–1.026× | 1.01× | 1.30× | 0 / 0 |
| top8 | 0.966× | 1.001× | 0.969× | 0.966–0.974× | 0.98× | 1.23× | 0 / 0 |
| Q37 URL ranking | 1.045× | 0.995× | 1.019× | 1.012–1.042× | 1.02× | 2.14× | 0 / 0 |
| Q38 Title ranking | 1.035× | 1.052× | 1.042× | 1.025–1.049× | 1.03× | 2.79× | 0 / 0 |
| exact-Title-8 | 1.077× | 0.963× | 0.967× | 0.963–0.978× | 0.98× | 1.39× | 0 / 0 |
| exact-URL-8 | 0.999× | 0.944× | 0.952× | 0.928–0.987× | 0.96× | 1.24× | 0 / 0 |
| exact-Referer-8 | 1.005× | 1.006× | 1.005× | 0.997–1.029× | 1.01× | 1.43× | 0 / 0 |
| short-be3-exact | 0.888× | 0.974× | 0.974× | 0.938–1.004× | 0.98× | 1.92× | 0 / 0 |
| self-many-exact | 1.042× | 1.060× | 1.042× | 1.036–1.082× | 1.04× | 1.24× | 0 / 0 |
| self-hot-group | 0.991× | 0.958× | 0.978× | 0.976–0.991× | 0.97× | 1.50× | 0 / 0 |
| self-many-group | 0.890× | 0.996× | 0.941× | 0.915–0.971× | 0.96× | 0.92× | 0 / 0 |
| self-spread-group | 0.941× | 0.965× | 0.958× | 0.954–0.961× | 0.96× | 1.51× | 0 / 0 |
| short-collisions-exact | 1.076× | 1.032× | 1.068× | 1.051–1.076× | 0.99× | 1.17× | 0 / 0 |
| large-4-exact | 0.977× | 0.928× | 0.943× | 0.928–0.953× | 0.92× | 0.73× | 0 / 0 |
| large-8-exact | 1.076× | 1.205× | 1.128× | 1.108–1.180× | 1.18× | 0.69× | 0 / 0 |
| large-17-group | 1.029× | 1.080× | 1.059× | 1.002–1.109× | 1.07× | 0.61× | 0 / 0 |
| large-27-exact | 1.114× | 1.159× | 1.132× | 1.119–1.146× | 1.15× | 0.45× | 0 / 0 |

### ahead-two

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.010× | 1.040× | 1.040× | 1.014–1.041× | 1.04× | 1.80× | 0 / 0 |
| Q13 phrase ranking | 1.022× | 1.175× | 1.131× | 1.091–1.200× | 1.16× | 1.59× | 1 / 1 |
| Q14 distinct users by phrase | 1.057× | 1.171× | 1.103× | 1.057–1.218× | 1.11× | 2.42× | 0 / 1 |
| Q15 engine and phrase ranking | 1.047× | 1.065× | 1.059× | 0.984–1.065× | 1.08× | 1.77× | 0 / 0 |
| phrases8 | 0.888× | 0.901× | 0.895× | 0.894–0.901× | 0.90× | 1.16× | 0 / 0 |
| top8 | 0.841× | 0.922× | 0.880× | 0.867–0.897× | 0.85× | 1.14× | 0 / 0 |
| Q37 URL ranking | 1.003× | 0.971× | 0.983× | 0.966–0.994× | 1.00× | 2.04× | 0 / 0 |
| Q38 Title ranking | 1.018× | 1.026× | 1.019× | 1.018–1.026× | 1.02× | 2.79× | 0 / 0 |
| exact-Title-8 | 1.041× | 0.936× | 0.978× | 0.958–0.999× | 0.98× | 1.38× | 0 / 0 |
| exact-URL-8 | 1.157× | 0.962× | 0.985× | 0.969–1.011× | 1.02× | 1.33× | 0 / 0 |
| exact-Referer-8 | 1.015× | 1.012× | 1.015× | 1.005–1.029× | 1.02× | 1.45× | 0 / 0 |
| short-be3-exact | 1.036× | 1.013× | 1.015× | 1.013–1.024× | 1.01× | 2.05× | 0 / 0 |
| self-many-exact | 1.096× | 1.071× | 1.084× | 1.071–1.096× | 1.07× | 1.29× | 0 / 0 |
| self-hot-group | 1.000× | 0.964× | 0.973× | 0.958–0.981× | 0.98× | 1.46× | 0 / 0 |
| self-many-group | 1.029× | 1.040× | 1.040× | 1.002–1.047× | 1.03× | 0.98× | 0 / 0 |
| self-spread-group | 0.966× | 0.962× | 0.966× | 0.952–0.970× | 0.96× | 1.50× | 0 / 0 |
| short-collisions-exact | 1.012× | 1.002× | 1.007× | 1.002–1.012× | 1.01× | 1.10× | 0 / 0 |
| large-4-exact | 0.971× | 0.971× | 0.971× | 0.955–0.987× | 0.94× | 0.79× | 0 / 0 |
| large-8-exact | 1.235× | 1.220× | 1.235× | 1.206–1.263× | 1.24× | 0.72× | 0 / 0 |
| large-17-group | 1.187× | 1.192× | 1.192× | 1.183–1.209× | 1.21× | 0.73× | 0 / 0 |
| large-27-exact | 1.156× | 1.231× | 1.208× | 1.204–1.230× | 1.22× | 0.44× | 0 / 0 |

[ahead48-a](ahead48-a.csv) · [ahead48-b](ahead48-b.csv)
