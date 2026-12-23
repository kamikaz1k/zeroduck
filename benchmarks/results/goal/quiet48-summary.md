## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 10 to 19 in A and 14 to 28 in B.

The 18 included queries from the expanded panel and the 0 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| control-copy | Panel cases | 1.009× | 2.81× | 1.016× | 2.21× | 8/18 |
| direct-index-quiet | Panel cases | 1.010× | 2.83× | 1.028× | 2.24× | 6/18 |
| direct-index-next | Panel cases | 1.024× | 2.85× | 1.067× | 2.32× | 8/18 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### control-copy

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| NYC taxi | 1.009× | 0.993× | 1.002× | 0.994–1.008× | 1.00× | 2.88× | 0 / 0 |
| Hits regions | 1.055× | 1.043× | 1.051× | 1.051–1.051× | 1.00× | 2.09× | 0 / 0 |
| SF10 lineitem | 0.989× | 1.005× | 0.997× | 0.996–1.002× | 1.00× | 2.67× | 0 / 0 |
| Q2 count | 1.047× | 0.989× | 1.003× | 0.989–1.014× | 1.01× | 7.69× | 0 / 0 |
| Q8 grouped count | 0.991× | 0.991× | 0.991× | 0.988–0.994× | 1.00× | 9.21× | 0 / 0 |
| URL nonempty | 1.001× | 1.002× | 1.002× | 0.996–1.006× | 0.98× | 4.78× | 0 / 0 |
| Title nonempty | 1.005× | 1.013× | 1.008× | 1.002–1.019× | 0.99× | 2.14× | 0 / 0 |
| Model nonempty | 0.991× | 0.990× | 0.990× | 0.981–1.002× | 1.00× | 4.43× | 0 / 0 |
| Q37 URL ranking | 0.997× | 0.981× | 0.987× | 0.979–1.004× | 0.99× | 2.07× | 0 / 0 |
| Q38 Title ranking | 1.025× | 1.004× | 1.019× | 1.010–1.027× | 1.01× | 2.75× | 0 / 0 |
| Q5 distinct users | 0.946× | 1.047× | 0.992× | 0.979–1.001× | 0.99× | 2.95× | 0 / 0 |
| Q6 distinct phrases | 1.018× | 1.166× | 1.048× | 1.019–1.087× | 1.04× | 1.69× | 0 / 0 |
| Q13 phrase ranking | 0.965× | 0.990× | 0.983× | 0.963–0.990× | 0.98× | 1.57× | 1 / 1 |
| Q21 URL contains | 0.982× | 1.008× | 0.997× | 0.993–1.001× | 1.00× | 3.34× | 0 / 2 |
| Q9 distinct users by region | 1.044× | 1.017× | 1.032× | 1.016–1.044× | 1.03× | 1.95× | 1 / 0 |
| Q11 distinct users by model | 1.023× | 1.005× | 1.014× | 1.012–1.016× | 1.01× | 2.33× | 0 / 0 |
| Q14 distinct users by phrase | 1.014× | 1.031× | 1.027× | 0.996–1.066× | 1.02× | 2.16× | 5 / 4 |
| Q15 engine and phrase ranking | 1.031× | 0.973× | 1.025× | 1.002–1.033× | 1.02× | 1.56× | 0 / 0 |

### direct-index-quiet

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| NYC taxi | 1.007× | 1.003× | 1.007× | 0.998–1.014× | 1.00× | 2.85× | 0 / 0 |
| Hits regions | 1.025× | 1.020× | 1.022× | 1.014–1.032× | 1.01× | 2.05× | 0 / 0 |
| SF10 lineitem | 0.994× | 0.997× | 0.994× | 0.993–0.997× | 0.99× | 2.68× | 0 / 0 |
| Q2 count | 1.040× | 1.006× | 1.011× | 1.001–1.037× | 1.01× | 7.79× | 0 / 0 |
| Q8 grouped count | 0.999× | 1.009× | 1.006× | 1.004–1.009× | 1.00× | 9.26× | 0 / 0 |
| URL nonempty | 0.989× | 1.002× | 0.998× | 0.996–1.001× | 1.01× | 4.82× | 0 / 0 |
| Title nonempty | 1.007× | 0.993× | 1.000× | 0.995–1.006× | 1.00× | 2.14× | 0 / 0 |
| Model nonempty | 1.013× | 0.988× | 0.998× | 0.992–1.018× | 0.98× | 4.40× | 0 / 0 |
| Q37 URL ranking | 0.995× | 1.000× | 0.995× | 0.987–1.001× | 1.01× | 2.11× | 0 / 0 |
| Q38 Title ranking | 0.997× | 0.962× | 0.988× | 0.982–0.994× | 1.00× | 2.68× | 0 / 0 |
| Q5 distinct users | 0.964× | 1.036× | 0.991× | 0.971–1.005× | 0.99× | 2.92× | 0 / 0 |
| Q6 distinct phrases | 0.998× | 1.073× | 1.002× | 1.000–1.007× | 1.01× | 1.60× | 0 / 0 |
| Q13 phrase ranking | 0.988× | 0.971× | 0.979× | 0.957–0.991× | 0.97× | 1.52× | 1 / 0 |
| Q21 URL contains | 0.987× | 0.979× | 0.987× | 0.964–0.994× | 0.98× | 3.43× | 0 / 0 |
| Q9 distinct users by region | 1.097× | 1.100× | 1.097× | 1.093–1.106× | 1.09× | 2.10× | 1 / 1 |
| Q11 distinct users by model | 1.035× | 1.027× | 1.031× | 1.027–1.036× | 1.02× | 2.42× | 0 / 0 |
| Q14 distinct users by phrase | 1.094× | 0.968× | 1.029× | 0.991–1.075× | 1.03× | 2.30× | 5 / 5 |
| Q15 engine and phrase ranking | 1.095× | 1.021× | 1.043× | 1.041–1.061× | 1.06× | 1.62× | 0 / 0 |

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| NYC taxi | 1.000× | 0.993× | 0.999× | 0.994–1.004× | 0.99× | 2.87× | 0 / 0 |
| Hits regions | 1.043× | 0.997× | 1.023× | 1.003–1.041× | 1.00× | 2.09× | 0 / 0 |
| SF10 lineitem | 0.990× | 1.001× | 1.001× | 0.999–1.006× | 1.00× | 2.66× | 0 / 0 |
| Q2 count | 1.057× | 1.002× | 1.020× | 1.016–1.026× | 1.02× | 7.71× | 0 / 0 |
| Q8 grouped count | 0.995× | 1.045× | 1.021× | 1.013–1.028× | 1.02× | 9.40× | 0 / 0 |
| URL nonempty | 0.997× | 1.010× | 1.001× | 0.997–1.009× | 1.00× | 4.82× | 0 / 0 |
| Title nonempty | 1.010× | 0.971× | 0.998× | 0.996–1.001× | 1.00× | 2.14× | 0 / 0 |
| Model nonempty | 0.987× | 0.992× | 0.988× | 0.976–0.990× | 0.99× | 4.34× | 0 / 0 |
| Q37 URL ranking | 1.008× | 0.987× | 0.999× | 0.988–1.000× | 1.00× | 2.11× | 0 / 0 |
| Q38 Title ranking | 0.987× | 1.004× | 0.995× | 0.990–1.006× | 0.99× | 2.75× | 0 / 0 |
| Q5 distinct users | 0.972× | 0.971× | 0.972× | 0.964–0.975× | 0.97× | 2.83× | 0 / 0 |
| Q6 distinct phrases | 1.058× | 1.020× | 1.049× | 1.016–1.068× | 1.05× | 1.66× | 0 / 0 |
| Q13 phrase ranking | 1.053× | 1.042× | 1.052× | 1.026–1.060× | 1.04× | 1.62× | 1 / 0 |
| Q21 URL contains | 1.040× | 1.011× | 1.025× | 1.015–1.029× | 1.02× | 3.41× | 0 / 1 |
| Q9 distinct users by region | 1.109× | 1.141× | 1.129× | 1.104–1.138× | 1.11× | 2.15× | 1 / 2 |
| Q11 distinct users by model | 1.024× | 1.014× | 1.019× | 1.014–1.020× | 1.01× | 2.39× | 0 / 0 |
| Q14 distinct users by phrase | 1.171× | 1.024× | 1.078× | 1.050–1.095× | 1.08× | 2.33× | 5 / 3 |
| Q15 engine and phrase ranking | 1.123× | 1.060× | 1.082× | 1.068–1.116× | 1.08× | 1.65× | 0 / 0 |

[quiet48-a](quiet48-a.csv) · [quiet48-b](quiet48-b.csv)
