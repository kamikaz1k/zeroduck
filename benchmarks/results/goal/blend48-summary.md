## Paired diagnostics against v46 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 15 to 34 in A and 14 to 80 in B.

The 6 included queries from the expanded panel and the 26 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| grow-seven | Panel cases | 1.008× | 1.92× | 0.961× | 1.74× | 2/6 |
| grow-seven | Other inputs | 0.996× | 0.94× | 1.036× | 0.69× | 7/26 |
| grow-blend | Panel cases | 1.007× | 1.91× | 0.980× | 1.78× | 2/6 |
| grow-blend | Other inputs | 1.000× | 0.94× | 1.074× | 0.71× | 10/26 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### grow-seven

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| large-8-exact | 1.020× | 1.142× | 1.060× | 1.020–1.098× | 1.05× | 0.66× | 0 / 0 |
| large-17-group | 1.153× | 1.235× | 1.222× | 1.137–1.235× | 1.24× | 0.68× | 0 / 0 |
| large-24-exact | 1.138× | 1.112× | 1.112× | 1.089–1.159× | 1.12× | 0.48× | 0 / 0 |
| large-27-exact | 0.957× | 1.020× | 0.985× | 0.967–1.000× | 1.02× | 0.43× | 0 / 0 |
| Q6 distinct phrases | 1.082× | 1.044× | 1.065× | 1.043–1.083× | 1.05× | 1.63× | 0 / 0 |
| Q13 phrase ranking | 1.012× | 1.094× | 1.026× | 1.013–1.037× | 1.03× | 1.74× | 0 / 0 |
| Q14 distinct users by phrase | 0.980× | 1.050× | 1.009× | 0.999–1.078× | 1.00× | 2.22× | 5 / 2 |
| Q15 engine and phrase ranking | 1.042× | 0.917× | 0.975× | 0.917–1.005× | 0.96× | 1.50× | 0 / 0 |
| Q37 URL ranking | 1.007× | 0.932× | 1.000× | 0.979–1.010× | 0.99× | 2.09× | 0 / 0 |
| Q38 Title ranking | 0.955× | 0.985× | 0.974× | 0.964–0.985× | 0.99× | 2.51× | 0 / 0 |
| phrases8 | 0.979× | 1.020× | 1.000× | 0.988–1.010× | 0.98× | 1.30× | 0 / 0 |
| top8 | 1.012× | 1.000× | 1.005× | 0.990–1.018× | 1.02× | 1.25× | 0 / 0 |
| report-Q14-8 | 1.008× | 1.002× | 1.006× | 1.002–1.008× | 1.01× | 1.55× | 0 / 0 |
| report-Q15-8 | 0.983× | 0.990× | 0.990× | 0.978–0.995× | 0.99× | 1.10× | 0 / 0 |
| self-spread-group | 0.970× | 1.002× | 0.988× | 0.984–1.009× | 0.98× | 1.51× | 0 / 0 |
| self-many-group | 0.999× | 1.005× | 1.000× | 0.999–1.005× | 1.00× | 0.90× | 0 / 0 |
| self-hot-group | 1.003× | 1.008× | 1.003× | 1.003–1.005× | 0.99× | 1.47× | 0 / 0 |
| self-many-exact | 0.980× | 1.001× | 0.992× | 0.982–1.001× | 0.99× | 1.30× | 0 / 0 |
| many-dense-SNAPPY-group | 0.987× | 0.955× | 0.987× | 0.962–0.997× | 0.99× | 0.56× | 0 / 0 |
| exact-Title-8 | 0.917× | 0.891× | 0.909× | 0.897–0.917× | 0.91× | 1.26× | 0 / 0 |
| exact-URL-8 | 0.852× | 0.896× | 0.866× | 0.860–0.872× | 0.88× | 1.17× | 0 / 0 |
| exact-Referer-8 | 0.898× | 0.933× | 0.900× | 0.898–0.911× | 0.90× | 1.18× | 0 / 0 |
| short-be7-group | 1.029× | 0.979× | 1.010× | 0.998–1.015× | 0.99× | 1.48× | 0 / 0 |
| short-collisions-exact | 1.227× | 0.977× | 0.997× | 0.969–1.042× | 1.02× | 1.04× | 0 / 0 |
| large-1-exact | 0.988× | 1.028× | 0.996× | 0.988–1.009× | 1.01× | 0.82× | 0 / 0 |
| large-2-exact | 0.963× | 0.992× | 0.972× | 0.959–0.985× | 0.99× | 0.80× | 0 / 0 |
| large-4-exact | 0.813× | 0.801× | 0.813× | 0.803–0.819× | 0.82× | 0.67× | 0 / 0 |
| large-12-exact | 1.180× | 1.113× | 1.170× | 1.113–1.186× | 1.18× | 0.61× | 0 / 0 |
| short-be3-group | 0.995× | 1.026× | 1.006× | 1.000–1.011× | 1.00× | 1.55× | 0 / 0 |
| mix-high | 1.010× | 0.985× | 0.998× | 0.989–1.010× | 1.01× | 0.70× | 0 / 0 |
| mix-long | 0.986× | 0.982× | 0.986× | 0.972–0.997× | 0.99× | 0.94× | 0 / 0 |
| composite-wide | 1.013× | 1.000× | 1.009× | 1.005–1.011× | 0.98× | 0.70× | 0 / 0 |

### grow-blend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| large-8-exact | 0.985× | 1.000× | 0.985× | 0.958–1.009× | 0.97× | 0.61× | 0 / 0 |
| large-17-group | 1.334× | 1.234× | 1.254× | 1.245–1.291× | 1.26× | 0.74× | 0 / 0 |
| large-24-exact | 1.228× | 1.156× | 1.176× | 1.163–1.193× | 1.19× | 0.50× | 0 / 0 |
| large-27-exact | 1.017× | 1.160× | 1.071× | 1.029–1.130× | 1.10× | 0.47× | 0 / 0 |
| Q6 distinct phrases | 1.040× | 1.073× | 1.055× | 1.040–1.073× | 1.05× | 1.70× | 0 / 0 |
| Q13 phrase ranking | 1.024× | 0.881× | 0.966× | 0.895–1.028× | 0.95× | 1.55× | 0 / 0 |
| Q14 distinct users by phrase | 0.979× | 1.195× | 1.016× | 0.979–1.058× | 1.01× | 2.19× | 5 / 4 |
| Q15 engine and phrase ranking | 1.017× | 0.857× | 0.984× | 0.926–0.993× | 0.97× | 1.51× | 0 / 0 |
| Q37 URL ranking | 1.035× | 1.026× | 1.033× | 1.029–1.035× | 1.03× | 2.13× | 0 / 0 |
| Q38 Title ranking | 0.968× | 0.992× | 0.990× | 0.974–0.990× | 0.99× | 2.58× | 0 / 0 |
| phrases8 | 0.987× | 1.016× | 0.999× | 0.994–1.010× | 0.99× | 1.32× | 0 / 0 |
| top8 | 1.015× | 0.997× | 1.009× | 1.002–1.013× | 1.02× | 1.27× | 0 / 0 |
| report-Q14-8 | 1.001× | 1.014× | 1.006× | 1.001–1.011× | 1.01× | 1.57× | 0 / 0 |
| report-Q15-8 | 1.006× | 1.002× | 1.002× | 0.998–1.005× | 0.98× | 1.12× | 0 / 0 |
| self-spread-group | 0.973× | 0.985× | 0.985× | 0.967–1.001× | 0.97× | 1.52× | 0 / 0 |
| self-many-group | 0.956× | 1.006× | 0.998× | 0.977–1.005× | 1.00× | 0.89× | 0 / 0 |
| self-hot-group | 1.009× | 1.017× | 1.011× | 1.004–1.019× | 1.02× | 1.44× | 0 / 0 |
| self-many-exact | 0.976× | 1.009× | 1.004× | 0.996–1.015× | 1.00× | 1.33× | 0 / 0 |
| many-dense-SNAPPY-group | 0.937× | 0.995× | 0.965× | 0.955–0.995× | 0.97× | 0.58× | 0 / 0 |
| exact-Title-8 | 0.920× | 0.877× | 0.891× | 0.884–0.908× | 0.91× | 1.26× | 0 / 0 |
| exact-URL-8 | 0.842× | 0.911× | 0.869× | 0.854–0.892× | 0.86× | 1.18× | 0 / 0 |
| exact-Referer-8 | 0.911× | 0.835× | 0.838× | 0.836–0.855× | 0.83× | 1.16× | 0 / 0 |
| short-be7-group | 1.008× | 1.021× | 1.018× | 1.017–1.021× | 1.00× | 1.51× | 0 / 0 |
| short-collisions-exact | 1.067× | 1.001× | 1.017× | 1.011–1.025× | 1.00× | 1.03× | 0 / 0 |
| large-1-exact | 0.983× | 1.010× | 0.996× | 0.991–1.010× | 0.98× | 0.80× | 0 / 0 |
| large-2-exact | 0.969× | 1.049× | 1.029× | 1.006–1.052× | 1.00× | 0.83× | 0 / 0 |
| large-4-exact | 0.794× | 0.751× | 0.784× | 0.774–0.792× | 0.79× | 0.63× | 0 / 0 |
| large-12-exact | 1.197× | 1.169× | 1.192× | 1.165–1.200× | 1.17× | 0.63× | 0 / 0 |
| short-be3-group | 1.069× | 1.003× | 1.017× | 1.003–1.032× | 1.00× | 1.58× | 0 / 0 |
| mix-high | 0.999× | 1.001× | 0.999× | 0.993–1.005× | 1.00× | 0.66× | 0 / 0 |
| mix-long | 1.013× | 0.969× | 0.996× | 0.976–1.013× | 1.00× | 0.94× | 0 / 0 |
| composite-wide | 1.020× | 0.977× | 1.014× | 0.986–1.017× | 1.00× | 0.69× | 0 / 0 |

[blend48-a](blend48-a.csv) · [blend48-b](blend48-b.csv)
