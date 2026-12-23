## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 39 in A and 21 to 90 in B.

The 3 included queries from the expanded panel and the 19 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| slots-four | Panel cases | 0.998× | 1.83× | 0.988× | 1.89× | 0/3 |
| slots-four | Other inputs | 1.071× | 1.10× | 1.060× | 1.00× | 10/19 |
| slots-two | Panel cases | 1.005× | 1.87× | 0.995× | 1.91× | 1/3 |
| slots-two | Other inputs | 1.077× | 1.11× | 1.068× | 1.00× | 13/19 |
| slots-one | Panel cases | 0.995× | 1.90× | 0.991× | 1.90× | 0/3 |
| slots-one | Other inputs | 0.965× | 0.99× | 0.963× | 0.91× | 4/19 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### slots-four

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 0.957× | 1.070× | 1.018× | 1.016–1.035× | 1.02× | 1.57× | 0 / 0 |
| Q14 distinct users by phrase | 0.996× | 0.950× | 0.996× | 0.926–1.019× | 0.98× | 2.07× | 11 / 7 |
| Q9 distinct users by region | 0.913× | 1.049× | 0.981× | 0.975–1.007× | 1.00× | 1.89× | 0 / 0 |
| report-Q15-8 | 1.066× | 1.066× | 1.066× | 1.061–1.071× | 1.05× | 1.28× | 0 / 0 |
| report-Q14-8 | 0.986× | 0.993× | 0.986× | 0.977–0.997× | 1.00× | 1.63× | 0 / 0 |
| report-Q9-8 | 1.006× | 1.005× | 1.005× | 1.000–1.011× | 1.01× | 1.28× | 0 / 0 |
| mix-high | 1.316× | 1.308× | 1.309× | 1.309–1.322× | 1.30× | 0.87× | 0 / 0 |
| mix-dense | 1.074× | 1.057× | 1.063× | 1.056–1.081× | 1.07× | 0.57× | 0 / 0 |
| mix-low | 1.245× | 1.259× | 1.248× | 1.242–1.252× | 1.25× | 0.85× | 0 / 0 |
| mix-long | 1.257× | 1.240× | 1.257× | 1.252–1.268× | 1.27× | 1.22× | 0 / 0 |
| mix-many | 1.259× | 1.138× | 1.237× | 1.229–1.245× | 1.21× | 0.79× | 0 / 0 |
| mix-both | 1.204× | 1.223× | 1.212× | 1.208–1.215× | 1.21× | 0.79× | 0 / 0 |
| composite-one | 0.943× | 1.001× | 0.995× | 0.967–1.001× | 1.00× | 0.96× | 0 / 0 |
| composite-sparse | 0.987× | 1.024× | 1.012× | 0.987–1.018× | 1.00× | 1.15× | 0 / 0 |
| composite-wide | 1.165× | 1.170× | 1.167× | 1.164–1.176× | 1.15× | 0.81× | 0 / 0 |
| composite-hot | 1.087× | 0.965× | 1.009× | 0.997–1.038× | 1.02× | 1.23× | 0 / 0 |
| distinct-sparse | 1.005× | 0.906× | 0.970× | 0.966–0.989× | 0.99× | 1.15× | 0 / 0 |
| distinct-hot | 0.996× | 0.998× | 0.996× | 0.993–0.996× | 0.98× | 2.04× | 0 / 0 |
| distinct-wide | 0.885× | 0.895× | 0.885× | 0.859–0.947× | 0.85× | 1.73× | 0 / 0 |
| pairs-taxi | 0.966× | 1.108× | 1.045× | 0.987–1.060× | 1.06× | 0.57× | 0 / 0 |
| pairs-runs | 1.024× | 1.012× | 1.020× | 1.015–1.022× | 1.00× | 2.17× | 0 / 0 |
| pairs-shuffled | 0.990× | 0.993× | 0.993× | 0.982–0.995× | 1.00× | 1.37× | 0 / 0 |

### slots-two

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.005× | 1.030× | 1.016× | 0.992–1.017× | 1.01× | 1.57× | 0 / 0 |
| Q14 distinct users by phrase | 0.995× | 0.982× | 0.995× | 0.989–0.998× | 1.00× | 2.20× | 11 / 7 |
| Q9 distinct users by region | 0.986× | 1.012× | 1.004× | 0.994–1.009× | 1.00× | 1.90× | 0 / 0 |
| report-Q15-8 | 1.078× | 1.082× | 1.080× | 1.078–1.082× | 1.09× | 1.31× | 0 / 0 |
| report-Q14-8 | 0.994× | 1.027× | 1.012× | 1.008–1.023× | 1.01× | 1.68× | 0 / 0 |
| report-Q9-8 | 1.011× | 0.985× | 0.995× | 0.986–0.997× | 0.99× | 1.27× | 0 / 0 |
| mix-high | 1.347× | 1.294× | 1.296× | 1.292–1.305× | 1.30× | 0.86× | 0 / 0 |
| mix-dense | 1.196× | 1.181× | 1.185× | 1.169–1.194× | 1.19× | 0.64× | 0 / 0 |
| mix-low | 1.270× | 1.214× | 1.235× | 1.219–1.240× | 1.27× | 0.90× | 0 / 0 |
| mix-long | 1.240× | 1.305× | 1.255× | 1.254–1.278× | 1.28× | 1.23× | 0 / 0 |
| mix-many | 1.341× | 1.411× | 1.375× | 1.350–1.407× | 1.33× | 0.89× | 0 / 0 |
| mix-both | 1.273× | 1.266× | 1.269× | 1.263–1.289× | 1.27× | 0.81× | 0 / 0 |
| composite-one | 0.981× | 0.988× | 0.981× | 0.980–0.995× | 0.98× | 0.96× | 0 / 0 |
| composite-sparse | 1.008× | 1.012× | 1.008× | 1.001–1.012× | 1.01× | 1.15× | 0 / 0 |
| composite-wide | 0.825× | 0.794× | 0.813× | 0.805–0.820× | 0.82× | 0.55× | 0 / 0 |
| composite-hot | 1.039× | 1.001× | 1.016× | 0.989–1.026× | 0.99× | 1.18× | 0 / 0 |
| distinct-sparse | 1.010× | 1.028× | 1.010× | 0.989–1.028× | 1.01× | 1.14× | 0 / 0 |
| distinct-hot | 1.020× | 1.005× | 1.010× | 1.005–1.016× | 1.02× | 2.07× | 0 / 0 |
| distinct-wide | 0.987× | 0.978× | 0.987× | 0.967–1.001× | 0.97× | 1.93× | 0 / 0 |
| pairs-taxi | 1.077× | 1.108× | 1.094× | 1.059–1.105× | 1.11× | 0.59× | 0 / 0 |
| pairs-runs | 1.008× | 0.996× | 1.004× | 0.996–1.010× | 1.01× | 2.17× | 0 / 0 |
| pairs-shuffled | 1.014× | 1.002× | 1.012× | 1.003–1.017× | 1.01× | 1.41× | 0 / 0 |

### slots-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 0.971× | 1.045× | 0.997× | 0.980–1.014× | 0.99× | 1.62× | 0 / 0 |
| Q14 distinct users by phrase | 0.974× | 1.022× | 0.993× | 0.960–1.019× | 0.98× | 2.15× | 11 / 9 |
| Q9 distinct users by region | 0.973× | 1.013× | 0.994× | 0.980–1.007× | 0.99× | 1.96× | 0 / 0 |
| report-Q15-8 | 1.077× | 1.091× | 1.080× | 1.079–1.085× | 1.12× | 1.33× | 0 / 0 |
| report-Q14-8 | 0.998× | 1.026× | 1.012× | 1.010–1.018× | 1.00× | 1.66× | 0 / 0 |
| report-Q9-8 | 1.023× | 0.955× | 0.979× | 0.977–0.981× | 0.99× | 1.26× | 0 / 0 |
| mix-high | 0.925× | 0.887× | 0.897× | 0.888–0.909× | 0.93× | 0.58× | 0 / 0 |
| mix-dense | 1.327× | 1.369× | 1.356× | 1.335–1.375× | 1.29× | 0.72× | 0 / 0 |
| mix-low | 0.832× | 0.863× | 0.841× | 0.835–0.848× | 0.89× | 0.57× | 0 / 0 |
| mix-long | 0.863× | 0.840× | 0.861× | 0.858–0.865× | 0.94× | 0.82× | 0 / 0 |
| mix-many | 1.106× | 1.105× | 1.106× | 1.105–1.119× | 1.12× | 0.72× | 0 / 0 |
| mix-both | 0.877× | 0.892× | 0.886× | 0.870–0.892× | 0.92× | 0.56× | 0 / 0 |
| composite-one | 0.996× | 0.987× | 0.992× | 0.984–0.997× | 0.98× | 0.99× | 0 / 0 |
| composite-sparse | 1.007× | 0.959× | 0.986× | 0.976–0.991× | 1.00× | 1.13× | 0 / 0 |
| composite-wide | 0.565× | 0.536× | 0.551× | 0.547–0.559× | 0.54× | 0.38× | 0 / 0 |
| composite-hot | 1.079× | 0.948× | 1.023× | 1.007–1.034× | 1.01× | 1.26× | 0 / 0 |
| distinct-sparse | 0.990× | 0.938× | 0.961× | 0.935–1.018× | 0.96× | 1.07× | 0 / 0 |
| distinct-hot | 1.024× | 1.011× | 1.017× | 1.011–1.024× | 1.00× | 2.05× | 0 / 0 |
| distinct-wide | 0.938× | 1.016× | 0.991× | 0.984–0.998× | 1.00× | 1.87× | 0 / 0 |
| pairs-taxi | 0.992× | 1.062× | 1.035× | 1.012–1.038× | 1.05× | 0.58× | 0 / 0 |
| pairs-runs | 1.018× | 0.980× | 0.989× | 0.982–1.010× | 1.00× | 2.16× | 0 / 0 |
| pairs-shuffled | 1.017× | 0.986× | 1.006× | 0.996–1.018× | 1.00× | 1.39× | 0 / 0 |

[slots48-a](slots48-a.csv) · [slots48-b](slots48-b.csv)
