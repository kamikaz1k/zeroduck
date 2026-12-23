## Repeating the same executable under two names

Both copies of v47 are byte-identical. The audit compares the staged files and the checksums recorded by the two guest runs. Each input has four complete blocks of twelve rounds. Both controls, DuckDB and direct offsets occupy every timing position equally often. Each engine follows every other equally often within a block including the preceding round.

Ratios use medians of matched rounds. A and B reverse the queries and exchange candidate positions. Above one favors the copy or the experimental reader. The last two columns count blocks where direct offsets beat both controls and blocks where it lost to both. There are no dropped calls.

| Query | Copy A | Copy B | Direct vs v47 | Direct vs copy | Direct vs DuckDB | Won both | Lost both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q14 distinct users by phrase | 0.997× | 1.023× | 1.075× | 1.029× | 2.26× | 3/4 | 0/4 |
| Q15 engine and phrase ranking | 0.977× | 1.037× | 1.066× | 1.040× | 1.69× | 3/4 | 1/4 |
| Q6 distinct phrases | 1.009× | 0.977× | 1.001× | 1.017× | 1.56× | 2/4 | 0/4 |
| Q13 phrase ranking | 1.016× | 1.019× | 1.015× | 0.983× | 1.50× | 1/4 | 2/4 |
| Q9 distinct users by region | 0.999× | 1.032× | 1.001× | 1.012× | 1.89× | 2/4 | 1/4 |
| Q11 distinct users by model | 1.007× | 1.008× | 1.001× | 1.001× | 2.37× | 1/4 | 1/4 |
| report-Q14-8 | 1.015× | 1.012× | 1.037× | 1.035× | 1.68× | 4/4 | 0/4 |
| report-Q15-8 | 1.020× | 0.986× | 1.047× | 1.060× | 1.25× | 4/4 | 0/4 |
| mix-long | 1.016× | 1.001× | 1.011× | 0.997× | 1.00× | 3/4 | 0/4 |
| mix-dense | 0.997× | 1.003× | 0.992× | 1.002× | 0.53× | 1/4 | 1/4 |
| Q37 URL ranking | 1.006× | 1.011× | 0.990× | 1.011× | 2.10× | 1/4 | 2/4 |
| Q38 Title ranking | 0.987× | 0.971× | 0.990× | 1.016× | 2.64× | 2/4 | 2/4 |

### Variation between blocks

Each reference time is the geometric mean of both v47 calls in that round. Ranges show the four block medians. A single series of identical runs measures variability during this experiment only. It cannot set a universal threshold.

| Query | Copy vs v47 | Direct vs reference | A | B | All |
|---|---:|---:|---:|---:|---:|
| Q14 distinct users by phrase | 0.991–1.023× | 1.058–1.251× | 1.088× | 1.069× | 1.078× |
| Q15 engine and phrase ranking | 0.925–1.051× | 1.016–1.155× | 1.079× | 1.051× | 1.056× |
| Q6 distinct phrases | 0.920–1.027× | 0.992–1.042× | 1.027× | 0.995× | 1.015× |
| Q13 phrase ranking | 0.993–1.079× | 0.970–1.031× | 1.025× | 0.996× | 1.013× |
| Q9 distinct users by region | 0.996–1.038× | 0.991–1.036× | 1.003× | 1.024× | 1.014× |
| Q11 distinct users by model | 0.975–1.016× | 0.994–1.028× | 1.003× | 1.012× | 1.010× |
| report-Q14-8 | 0.990–1.030× | 1.030–1.173× | 1.044× | 1.034× | 1.036× |
| report-Q15-8 | 0.985–1.024× | 1.044–1.073× | 1.050× | 1.064× | 1.055× |
| mix-long | 0.993–1.024× | 0.994–1.028× | 1.002× | 1.005× | 1.004× |
| mix-dense | 0.994–1.022× | 0.978–1.017× | 1.002× | 0.982× | 0.993× |
| Q37 URL ranking | 0.995–1.014× | 0.984–1.012× | 1.000× | 0.990× | 0.995× |
| Q38 Title ranking | 0.952–0.992× | 0.977–1.013× | 1.001× | 1.008× | 1.004× |

See the [elapsed and CPU results](noise48-summary.md) and [host paging data](noise48-paging.md).
