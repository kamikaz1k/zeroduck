# Repeating `exact-dense` against v47

4 orders, 80 paired rounds per shared input. 31 inputs appear in every run. 5 are in the expanded suite. Only these common inputs appear here. The experiments use different sets of readers and run under different host loads. Each order has equal weight in the cross-run comparisons. No measurements from the warmups enter the table.

## Time across the shared panel subset

Times are sums of per-query medians in milliseconds within each order. Host load is the range of one-minute averages over that whole order. Neither the per-order ratios nor the query scores are a complete release result.

| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [marker48-a](marker48-summary.md) | 20 | 13–18 | 1014.1 | 1039.2 | 1786.6 | 0.976× | 1.719× |
| [marker48-b](marker48-summary.md) | 20 | 10–16 | 1051.1 | 1041.1 | 1906.0 | 1.010× | 1.831× |
| [publish48-a](publish48-summary.md) | 20 | 11–17 | 996.1 | 1009.2 | 1795.5 | 0.987× | 1.779× |
| [publish48-b](publish48-summary.md) | 20 | 11–17 | 1067.0 | 1016.9 | 1845.5 | 1.049× | 1.815× |

## Repeated effects

The table reports medians of paired effects from each order. The range spans all orders. Saved time is the paired v47 time minus reader time. CPU is a ratio of whole-guest CPU times. Disk counts all calls with guest reads, in v47 / DuckDB / reader order. These counts can include other guest work. The counts describe repeatability. They do not establish significance.

| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 3/4 | 1.019× | 0.972–1.082× | +4.41 | 1.019× | 1.631× | 7 / 0 / 7 |
| Q13 phrase ranking | 2/4 | 1.008× | 0.956–1.076× | +1.93 | 0.999× | 1.572× | 1 / 0 / 0 |
| Q15 engine and phrase ranking | 1/4 | 0.983× | 0.953–1.023× | -6.04 | 0.981× | 1.613× | 2 / 2 / 1 |
| Q5 distinct users | 1/4 | 0.994× | 0.983–1.043× | -0.71 | 0.993× | 2.939× | 0 / 0 / 0 |
| phrases8 | 4/4 | 1.037× | 1.031–1.041× | +1.03 | 1.033× | 1.335× | 0 / 0 / 0 |
| top8 | 1/4 | 0.998× | 0.977–1.002× | -0.07 | 1.000× | 1.256× | 0 / 0 / 0 |
| exact-Title-8 | 3/4 | 1.022× | 0.985–1.027× | +2.85 | 1.022× | 1.431× | 0 / 0 / 0 |
| exact-URL-8 | 3/4 | 1.014× | 0.980–1.096× | +1.69 | 1.030× | 1.380× | 0 / 0 / 0 |
| exact-Referer-8 | 4/4 | 1.034× | 1.020–1.051× | +3.64 | 1.022× | 1.385× | 0 / 0 / 0 |
| exact-MobilePhoneModel-8 | 2/4 | 1.005× | 0.917–1.034× | +0.01 | 0.996× | 4.129× | 0 / 0 / 0 |
| self-hot-exact | 1/4 | 0.996× | 0.972–1.002× | -0.03 | 1.012× | 2.042× | 0 / 0 / 0 |
| self-many-exact | 4/4 | 1.115× | 1.076–1.131× | +2.98 | 1.114× | 1.394× | 0 / 0 / 0 |
| self-dict-exact | 2/4 | 1.001× | 0.997–1.024× | +0.00 | 1.004× | 2.203× | 0 / 0 / 0 |
| self-spread-exact | 3/4 | 1.005× | 0.998–1.013× | +0.04 | 1.003× | 2.046× | 0 / 0 / 0 |
| short-variable-exact | 1/4 | 0.984× | 0.978–1.056× | -0.06 | 1.003× | 1.127× | 0 / 0 / 0 |
| short-be2-exact | 3/4 | 1.031× | 0.995–1.041× | +0.05 | 1.028× | 2.455× | 0 / 0 / 0 |
| short-le3-exact | 3/4 | 1.016× | 0.965–1.065× | +0.02 | 1.029× | 2.324× | 0 / 0 / 0 |
| short-be16-exact | 3/4 | 1.008× | 0.996–1.030× | +0.04 | 1.025× | 0.865× | 0 / 0 / 0 |
| short-digits-exact | 2/4 | 0.985× | 0.951–1.053× | -0.03 | 1.000× | 1.452× | 0 / 0 / 0 |
| short-collisions-exact | 2/4 | 1.002× | 0.992–1.031× | +0.01 | 0.995× | 1.123× | 0 / 0 / 0 |
| equal-none-small-exact | 2/4 | 0.995× | 0.969–1.030× | -0.02 | 0.995× | 1.082× | 0 / 0 / 0 |
| equal-none-border-exact | 2/4 | 0.999× | 0.965–1.030× | -0.01 | 1.000× | 1.130× | 0 / 0 / 0 |
| equal-none-medium-exact | 3/4 | 1.017× | 0.989–1.043× | +0.08 | 0.999× | 1.262× | 0 / 0 / 0 |
| equal-none-longer-exact | 3/4 | 1.005× | 0.996–1.032× | +0.03 | 1.015× | 1.447× | 0 / 0 / 0 |
| equal-snappy-small-exact | 3/4 | 1.011× | 1.000–1.034× | +0.04 | 0.996× | 1.061× | 0 / 0 / 0 |
| equal-snappy-medium-exact | 3/4 | 1.013× | 0.990–1.023× | +0.06 | 1.002× | 1.183× | 0 / 0 / 0 |
| equal-snappy-longer-exact | 2/4 | 1.004× | 0.988–1.053× | +0.03 | 1.023× | 1.448× | 0 / 0 / 0 |
| large-4-exact | 4/4 | 1.131× | 1.101–1.142× | +6.43 | 1.084× | 0.881× | 0 / 0 / 0 |
| large-12-exact | 4/4 | 1.097× | 1.066–1.109× | +19.77 | 1.070× | 0.590× | 0 / 0 / 0 |
| large-17-exact | 4/4 | 1.102× | 1.034–1.189× | +34.55 | 1.077× | 0.592× | 0 / 0 / 0 |
| Q37 URL ranking | 1/4 | 0.984× | 0.960–1.003× | -0.42 | 0.997× | 2.115× | 0 / 0 / 0 |

## Each order

The same v47 executable is the reference in every column.

| Input | [marker48-a](marker48-a.csv) | [marker48-b](marker48-b.csv) | [publish48-a](publish48-a.csv) | [publish48-b](publish48-b.csv) |
|---|---:|---:|---:|---:|
| Q6 distinct phrases | 1.017× | 0.972× | 1.021× | 1.082× |
| Q13 phrase ranking | 0.995× | 1.021× | 0.956× | 1.076× |
| Q15 engine and phrase ranking | 0.981× | 0.953× | 0.985× | 1.023× |
| Q5 distinct users | 0.983× | 1.043× | 0.998× | 0.990× |
| phrases8 | 1.039× | 1.041× | 1.031× | 1.036× |
| top8 | 0.998× | 0.998× | 0.977× | 1.002× |
| exact-Title-8 | 1.022× | 0.985× | 1.027× | 1.022× |
| exact-URL-8 | 1.096× | 1.003× | 1.024× | 0.980× |
| exact-Referer-8 | 1.051× | 1.030× | 1.039× | 1.020× |
| exact-MobilePhoneModel-8 | 0.989× | 1.034× | 0.917× | 1.021× |
| self-hot-exact | 0.995× | 1.002× | 0.972× | 0.998× |
| self-many-exact | 1.100× | 1.076× | 1.130× | 1.131× |
| self-dict-exact | 1.024× | 1.000× | 0.997× | 1.003× |
| self-spread-exact | 1.002× | 1.007× | 1.013× | 0.998× |
| short-variable-exact | 0.979× | 1.056× | 0.978× | 0.988× |
| short-be2-exact | 1.036× | 1.041× | 1.025× | 0.995× |
| short-le3-exact | 0.965× | 1.065× | 1.028× | 1.003× |
| short-be16-exact | 1.030× | 0.996× | 1.002× | 1.014× |
| short-digits-exact | 0.951× | 1.014× | 0.956× | 1.053× |
| short-collisions-exact | 1.011× | 0.993× | 1.031× | 0.992× |
| equal-none-small-exact | 1.007× | 1.030× | 0.969× | 0.984× |
| equal-none-border-exact | 1.015× | 0.982× | 0.965× | 1.030× |
| equal-none-medium-exact | 0.989× | 1.043× | 1.021× | 1.013× |
| equal-none-longer-exact | 1.009× | 1.032× | 0.996× | 1.000× |
| equal-snappy-small-exact | 1.034× | 1.000× | 1.020× | 1.002× |
| equal-snappy-medium-exact | 1.008× | 1.023× | 0.990× | 1.017× |
| equal-snappy-longer-exact | 0.988× | 1.020× | 0.988× | 1.053× |
| large-4-exact | 1.142× | 1.132× | 1.131× | 1.101× |
| large-12-exact | 1.094× | 1.109× | 1.066× | 1.100× |
| large-17-exact | 1.189× | 1.132× | 1.072× | 1.034× |
| Q37 URL ranking | 0.960× | 0.987× | 1.003× | 0.981× |
