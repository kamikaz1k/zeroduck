# What the two scalar changes add to the combined reader

All four readers and DuckDB ran in the same 40 rounds per query. Combined uses the direct offset stream, smaller reducer index and next-slot prefetch. Sign packs the scalar presence bit with the length. Once also counts the winning PLAIN insertion at publication. Both changes apply only to scalar byte DISTINCT. The real cases include two search-phrase scales and four other fields. The generated keys vary width, order, cardinality and encoding. The remaining queries are controls. A and B reverse both query and candidate order. [Reader names and checks](fused48-summary.md)

The totals sum independent per-query median milliseconds. Larger ratios favor the reader on the right. These are subsets, separate from the complete pass and release results.

| Subset | Order | v47 | Combined | Sign | Once | DuckDB | Combined / Sign | Sign / Once | Combined / Once | DuckDB / Once |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Real | A | 656.29 | 646.37 | 619.47 | 635.50 | 990.33 | 1.043× | 0.975× | 1.017× | 1.558× |
| Real | B | 637.16 | 640.48 | 632.56 | 614.99 | 986.70 | 1.013× | 1.029× | 1.041× | 1.604× |
| Real | Both | 640.94 | 642.47 | 629.98 | 626.60 | 989.69 | 1.020× | 1.005× | 1.025× | 1.579× |
| Generated | A | 754.77 | 672.03 | 677.73 | 691.45 | 517.63 | 0.992× | 0.980× | 0.972× | 0.749× |
| Generated | B | 797.64 | 694.48 | 707.46 | 728.06 | 536.05 | 0.982× | 0.972× | 0.954× | 0.736× |
| Generated | Both | 777.30 | 674.33 | 695.65 | 695.05 | 518.46 | 0.969× | 1.001× | 0.970× | 0.746× |
| Controls | A | 1658.50 | 1496.07 | 1633.81 | 1520.30 | 3259.53 | 0.916× | 1.075× | 0.984× | 2.144× |
| Controls | B | 1599.51 | 1612.52 | 1583.22 | 1582.29 | 3304.46 | 1.019× | 1.001× | 1.019× | 2.088× |
| Controls | Both | 1639.53 | 1524.53 | 1629.33 | 1537.81 | 3242.86 | 0.936× | 1.060× | 0.991× | 2.109× |

## Paired changes by query

Each ratio is the median of same-round elapsed-time ratios. The saving, wins and CPU ratio compare Once with Combined. CPU includes other guest work. Small changes can also appear on unaffected controls.

| Query | Combined / Sign A | B | Sign / Once A | B | Combined / Once A | B | Saved ms | Wins | CPU | DuckDB / Once |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 1.024× | 0.966× | 0.940× | 1.099× | 1.067× | 0.991× | +2.43 | 20/40 | 1.004× | 1.759× |
| phrases8 | 1.055× | 1.036× | 0.988× | 1.012× | 1.061× | 1.038× | +1.51 | 30/40 | 1.047× | 1.326× |
| exact-Title-8 | 1.074× | 1.081× | 1.001× | 0.990× | 0.979× | 1.011× | -0.78 | 20/40 | 1.010× | 1.528× |
| exact-URL-8 | 1.041× | 1.097× | 0.998× | 0.979× | 1.032× | 1.115× | +4.81 | 28/40 | 1.069× | 1.398× |
| exact-Referer-8 | 1.038× | 1.073× | 1.038× | 0.961× | 1.014× | 1.049× | +4.19 | 24/40 | 1.021× | 1.417× |
| exact-MobilePhoneModel-8 | 1.029× | 0.983× | 0.960× | 1.017× | 0.948× | 1.001× | -0.01 | 19/40 | 1.002× | 4.097× |
| self-hot-exact | 0.988× | 0.966× | 0.999× | 1.036× | 0.995× | 1.002× | -0.01 | 20/40 | 1.005× | 1.901× |
| self-many-exact | 1.008× | 0.989× | 1.031× | 1.010× | 1.027× | 0.993× | +0.65 | 24/40 | 1.018× | 1.279× |
| self-dict-exact | 0.982× | 1.000× | 1.044× | 1.014× | 0.954× | 1.011× | -0.01 | 20/40 | 1.000× | 2.291× |
| self-spread-exact | 1.000× | 1.006× | 1.009× | 0.996× | 1.011× | 0.996× | +0.01 | 20/40 | 0.995× | 1.906× |
| short-variable-exact | 1.024× | 0.958× | 1.008× | 1.068× | 1.020× | 1.013× | +0.06 | 22/40 | 1.008× | 1.198× |
| short-be2-exact | 1.008× | 1.009× | 0.999× | 1.007× | 1.031× | 1.040× | +0.05 | 25/40 | 1.013× | 2.337× |
| short-le3-exact | 0.963× | 0.991× | 1.050× | 1.024× | 1.023× | 1.027× | +0.05 | 22/40 | 0.990× | 2.298× |
| short-be16-exact | 1.031× | 1.043× | 1.051× | 1.020× | 0.999× | 1.038× | +0.16 | 22/40 | 1.064× | 0.854× |
| short-digits-exact | 0.985× | 0.969× | 1.048× | 1.035× | 0.996× | 0.992× | -0.02 | 19/40 | 1.012× | 1.423× |
| short-collisions-exact | 1.028× | 1.004× | 0.989× | 0.950× | 1.015× | 0.960× | +0.01 | 20/40 | 0.993× | 1.191× |
| equal-none-small-exact | 1.032× | 1.015× | 0.959× | 1.007× | 0.943× | 1.014× | -0.08 | 19/40 | 0.987× | 1.050× |
| equal-none-border-exact | 0.973× | 1.041× | 1.027× | 0.975× | 1.009× | 1.017× | +0.04 | 22/40 | 1.000× | 1.177× |
| equal-none-medium-exact | 0.974× | 1.029× | 0.981× | 0.966× | 0.956× | 0.973× | -0.18 | 16/40 | 0.983× | 1.198× |
| equal-none-longer-exact | 1.004× | 0.991× | 1.037× | 0.988× | 1.039× | 0.961× | -0.00 | 20/40 | 0.998× | 1.465× |
| equal-snappy-small-exact | 0.962× | 1.032× | 1.014× | 0.964× | 0.957× | 1.020× | -0.10 | 17/40 | 0.991× | 1.078× |
| equal-snappy-medium-exact | 1.009× | 1.019× | 0.939× | 0.987× | 0.961× | 1.010× | -0.07 | 19/40 | 0.973× | 1.169× |
| equal-snappy-longer-exact | 1.027× | 1.013× | 1.008× | 1.018× | 1.007× | 1.016× | +0.08 | 22/40 | 1.015× | 1.436× |
| large-4-exact | 1.074× | 1.047× | 0.943× | 0.993× | 0.962× | 1.065× | +1.22 | 23/40 | 1.042× | 0.798× |
| large-12-exact | 0.964× | 0.973× | 1.012× | 1.092× | 0.981× | 1.035× | +0.38 | 20/40 | 0.999× | 0.631× |
| large-17-exact | 1.021× | 1.004× | 0.981× | 0.987× | 1.001× | 0.979× | +0.36 | 21/40 | 1.003× | 0.610× |
| Q13 phrase ranking | 0.898× | 1.139× | 1.089× | 1.037× | 0.997× | 1.236× | +7.74 | 22/40 | 1.039× | 1.780× |
| Q15 engine and phrase ranking | 0.963× | 1.107× | 1.056× | 0.909× | 0.991× | 0.974× | -5.89 | 20/40 | 0.988× | 1.652× |
| Q5 distinct users | 0.999× | 1.021× | 1.006× | 1.052× | 0.990× | 1.099× | +5.86 | 21/40 | 1.042× | 3.023× |
| top8 | 0.990× | 0.994× | 1.010× | 1.014× | 0.979× | 0.994× | -0.55 | 16/40 | 0.985× | 1.236× |
| Q37 URL ranking | 1.000× | 0.985× | 1.011× | 1.020× | 0.988× | 0.997× | -0.10 | 17/40 | 0.981× | 2.064× |
| Q9 distinct users by region | 0.901× | 1.010× | 1.017× | 1.029× | 0.921× | 1.006× | -6.34 | 19/40 | 0.968× | 2.207× |
| Q11 distinct users by model | 0.983× | 0.997× | 1.042× | 1.011× | 1.017× | 1.005× | +0.48 | 23/40 | 1.016× | 2.375× |
| Q14 distinct users by phrase | 0.826× | 0.969× | 1.082× | 1.067× | 0.883× | 1.013× | -20.85 | 16/40 | 0.947× | 2.528× |
| Q38 Title ranking | 1.040× | 1.007× | 1.010× | 1.002× | 1.048× | 0.997× | +0.20 | 22/40 | 1.005× | 2.615× |
| pairs-runs | 0.998× | 1.005× | 0.972× | 0.976× | 0.979× | 0.982× | -0.17 | 18/40 | 0.995× | 2.208× |
| pairs-shuffled | 1.034× | 0.993× | 1.022× | 1.047× | 1.037× | 1.009× | +0.48 | 23/40 | 1.033× | 1.545× |
| self-many-group | 0.966× | 0.971× | 1.006× | 1.004× | 0.995× | 1.013× | +0.15 | 20/40 | 1.003× | 0.912× |
