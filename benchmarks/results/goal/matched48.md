# Whole passes and the operations reached on each query

[Untimed controls](paths48.md) show where the reader with all three changes reached a direct offset store, compact reducer lookup or extra prefetch. Only that reader has all three changes. The reader without the prefetch and the identical control use the same query groupings for comparison. The queue guard can execute even if no extra prefetch is issued. A route can vary with allocation or scheduling. The table includes every measured query and pass.

For each set of queries sum the observed times in a pass, then compare with v47 and DuckDB in that pass. A and B are medians of paired speedups over v47. A ratio over one favors the trial. CPU ratios compare guest CPU time, including other guest activity. A positive saving is a median paired improvement in milliseconds. A positive gap is time still needed to halve DuckDB’s elapsed total. Read counts list individual queries with a positive guest read delta in v47, trial, DuckDB order. No time is corrected for load, read volume or inactive paths.

## Other 14 · [control-copy](alternate-control47.md) · 12 passes

The two reader binaries are byte-identical.

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 0.801× | 1.414× | 1.024× | 7/12 | 1.057× | +14.86 | 1.637× | 1.675× | 1 → 2 | +103.94 | 1 / 0 / 0 |
| Index | 4 | 1.112× | 1.792× | 1.191× | 8/12 | 1.239× | +13.13 | 1.989× | 2.355× | 6 → 9 | -11.86 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 0.853× | 1.484× | 0.951× | 5/12 | 0.984× | -6.60 | 2.361× | 2.164× | 8 → 10 | -11.27 | 0 / 0 / 0 |
| Queue guard only | 3 | 0.892× | 1.028× | 0.951× | 5/12 | 0.981× | -2.23 | 1.172× | 1.277× | 1 → 0 | +18.23 | 1 / 0 / 0 |
| Offsets + Prefetch | 1 | 0.992× | 1.262× | 1.084× | 8/12 | 1.078× | +8.57 | 0.884× | 1.028× | 0 → 0 | +50.32 | 0 / 0 / 0 |
| Prefetch | 2 | 0.873× | 1.125× | 0.971× | 5/12 | 1.003× | -4.93 | 1.328× | 1.218× | 1 → 1 | +94.29 | 0 / 0 / 0 |
| None observed | 3 | 0.921× | 0.762× | 0.816× | 4/12 | 0.839× | -11.67 | 3.331× | 2.589× | 10 → 10 | -18.12 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Distinct titles | 123.91 | -13.06 | 0.869× | 0.887× | 0.869× | 1.131× | 2/12 | +52.44 | 0 / 0 / 0 |
| Original URL and search engine | 113.15 | +8.57 | 0.992× | 1.262× | 1.078× | 1.028× | 0/12 | +50.32 | 0 / 0 / 0 |
| Distinct original URLs | 88.17 | +3.06 | 0.888× | 1.430× | 1.032× | 1.141× | 1/12 | +35.36 | 0 / 0 / 0 |
| Minor version and OS | 27.90 | -0.46 | 0.977× | 1.036× | 0.951× | 1.023× | 1/12 | +12.77 | 0 / 0 / 0 |
| Country and OS | 19.99 | -0.20 | 0.778× | 1.291× | 0.994× | 1.640× | 2/12 | +2.86 | 1 / 0 / 0 |
| Users by campaign source | 8.95 | +0.91 | 1.043× | 1.358× | 1.050× | 1.526× | 1/12 | +2.30 | 0 / 0 / 0 |
| Distinct campaigns | 2.36 | +0.00 | 1.239× | 0.900× | 1.029× | 3.166× | 11/12 | -1.21 | 0 / 0 / 0 |
| Distinct client addresses | 13.08 | -1.03 | 1.115× | 0.763× | 0.945× | 2.620× | 9/12 | -3.57 | 0 / 0 / 0 |
| Users by agent | 18.62 | +6.82 | 1.292× | 1.670× | 1.407× | 2.421× | 9/12 | -3.77 | 0 / 0 / 0 |
| Users by language | 21.38 | +1.01 | 1.014× | 1.355× | 1.026× | 2.460× | 8/12 | -4.79 | 0 / 0 / 0 |
| Users by OS | 19.43 | +6.19 | 1.013× | 1.494× | 1.272× | 2.587× | 9/12 | -5.35 | 0 / 0 / 0 |
| Original URL starts with https:// | 7.07 | -1.99 | 0.878× | 0.733× | 0.916× | 4.266× | 12/12 | -8.55 | 0 / 0 / 0 |
| Referer contains www. | 43.54 | -7.43 | 0.905× | 0.815× | 0.807× | 2.496× | 9/12 | -10.93 | 0 / 0 / 0 |
| Top titles by users | 140.00 | -6.60 | 0.853× | 1.484× | 0.984× | 2.164× | 10/12 | -11.27 | 0 / 0 / 0 |

## Other 14 · [direct-index](alternate-direct-list48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 0.961× | 0.945× | 0.955× | 10/24 | 0.979× | -27.93 | 1.788× | 1.729× | 5 → 6 | +86.40 | 0 / 0 / 2 |
| Index | 4 | 1.023× | 1.020× | 1.020× | 12/24 | 0.997× | +1.00 | 1.938× | 1.955× | 11 → 11 | +1.68 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 0.954× | 0.987× | 0.954× | 11/24 | 0.987× | -6.04 | 2.064× | 2.183× | 15 → 14 | -12.63 | 0 / 0 / 2 |
| Queue guard only | 3 | 0.923× | 1.186× | 1.002× | 12/24 | 0.986× | +0.08 | 1.276× | 1.288× | 3 → 3 | +16.71 | 0 / 0 / 0 |
| Offsets + Prefetch | 1 | 1.039× | 0.981× | 1.007× | 13/24 | 1.030× | +0.68 | 1.053× | 1.009× | 2 → 2 | +53.63 | 0 / 0 / 0 |
| Prefetch | 2 | 0.953× | 0.984× | 0.984× | 10/24 | 0.974× | -2.88 | 1.474× | 1.319× | 5 → 4 | +61.33 | 0 / 0 / 0 |
| None observed | 3 | 1.012× | 1.019× | 1.019× | 13/24 | 0.987× | +0.86 | 3.450× | 3.633× | 22 → 23 | -37.81 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 109.11 | +0.68 | 1.039× | 0.981× | 1.030× | 1.009× | 2/24 | +53.63 | 0 / 0 / 0 |
| Distinct original URLs | 86.43 | -3.42 | 0.950× | 0.976× | 0.978× | 1.215× | 3/24 | +32.60 | 0 / 0 / 0 |
| Distinct titles | 94.73 | +0.70 | 0.946× | 1.015× | 1.002× | 1.553× | 6/24 | +20.26 | 0 / 0 / 0 |
| Minor version and OS | 24.21 | -0.36 | 0.901× | 1.147× | 0.971× | 1.043× | 2/24 | +10.35 | 0 / 0 / 0 |
| Country and OS | 19.96 | -0.51 | 1.011× | 0.973× | 0.976× | 1.266× | 3/24 | +7.30 | 0 / 0 / 0 |
| Users by campaign source | 9.14 | -0.09 | 1.092× | 0.904× | 1.035× | 1.410× | 6/24 | +2.77 | 0 / 0 / 0 |
| Users by OS | 21.50 | -0.24 | 0.857× | 1.032× | 0.973× | 2.005× | 12/24 | -0.07 | 0 / 0 / 0 |
| Users by agent | 20.75 | +0.29 | 0.973× | 1.029× | 1.032× | 2.027× | 12/24 | -0.22 | 0 / 0 / 0 |
| Distinct campaigns | 1.98 | +0.08 | 0.935× | 1.107× | 1.042× | 3.901× | 23/24 | -1.91 | 0 / 0 / 0 |
| Users by language | 21.45 | -1.29 | 0.962× | 0.886× | 0.950× | 2.289× | 15/24 | -2.71 | 0 / 0 / 0 |
| Distinct client addresses | 10.42 | -0.11 | 0.985× | 0.994× | 0.974× | 3.140× | 20/24 | -5.47 | 0 / 0 / 0 |
| Original URL starts with https:// | 5.32 | +0.13 | 1.021× | 1.026× | 1.001× | 5.137× | 24/24 | -8.18 | 0 / 0 / 0 |
| Top titles by users | 135.24 | -6.04 | 0.954× | 0.987× | 0.987× | 2.183× | 14/24 | -12.63 | 0 / 0 / 2 |
| Referer contains www. | 32.33 | -0.06 | 0.998× | 0.998× | 0.995× | 3.452× | 23/24 | -21.40 | 0 / 0 / 0 |

## Other 14 · [direct-index-next](alternate-prefetch-list48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 0.994× | 0.940× | 0.957× | 11/24 | 0.967× | -34.68 | 1.819× | 1.668× | 7 → 3 | +94.84 | 0 / 0 / 2 |
| Index | 4 | 1.025× | 1.005× | 1.019× | 14/24 | 1.026× | +1.16 | 2.248× | 2.393× | 18 → 19 | -11.86 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 1.072× | 1.066× | 1.072× | 15/24 | 1.067× | +8.82 | 2.201× | 2.241× | 14 → 17 | -14.25 | 0 / 0 / 2 |
| Queue guard only | 3 | 0.854× | 1.000× | 0.923× | 11/24 | 0.951× | -4.03 | 1.207× | 1.234× | 1 → 0 | +20.44 | 0 / 0 / 0 |
| Offsets + Prefetch | 1 | 1.090× | 0.969× | 1.001× | 12/24 | 0.969× | +0.17 | 1.072× | 1.015× | 1 → 1 | +47.76 | 0 / 0 / 0 |
| Prefetch | 2 | 0.887× | 0.973× | 0.972× | 9/24 | 0.963× | -4.47 | 1.359× | 1.320× | 1 → 0 | +56.15 | 0 / 0 / 0 |
| None observed | 3 | 1.017× | 0.939× | 0.976× | 11/24 | 0.973× | -1.11 | 3.138× | 2.992× | 23 → 22 | -26.23 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 99.58 | +0.17 | 1.090× | 0.969× | 0.969× | 1.015× | 1/24 | +47.76 | 0 / 0 / 0 |
| Distinct original URLs | 76.13 | +0.81 | 1.012× | 1.007× | 1.011× | 1.238× | 0/24 | +29.85 | 0 / 0 / 0 |
| Distinct titles | 91.20 | -4.97 | 0.862× | 0.951× | 0.935× | 1.411× | 1/24 | +26.51 | 0 / 0 / 0 |
| Minor version and OS | 24.59 | +1.48 | 1.061× | 1.131× | 1.074× | 1.056× | 0/24 | +10.87 | 0 / 0 / 0 |
| Country and OS | 21.12 | -0.33 | 0.966× | 1.072× | 0.995× | 1.110× | 2/24 | +8.68 | 0 / 0 / 0 |
| Users by campaign source | 7.98 | +0.43 | 0.971× | 1.145× | 1.038× | 1.834× | 10/24 | +0.59 | 0 / 0 / 0 |
| Distinct campaigns | 1.98 | -0.00 | 1.031× | 0.953× | 0.954× | 3.473× | 23/24 | -1.47 | 0 / 0 / 0 |
| Users by OS | 17.86 | -0.51 | 1.019× | 0.960× | 0.997× | 2.318× | 17/24 | -3.14 | 0 / 0 / 0 |
| Users by agent | 17.56 | +0.02 | 1.009× | 0.995× | 1.003× | 2.352× | 18/24 | -3.22 | 0 / 0 / 0 |
| Distinct client addresses | 10.09 | +0.43 | 1.048× | 1.005× | 0.989× | 2.847× | 22/24 | -4.25 | 0 / 0 / 0 |
| Original URL starts with https:// | 5.91 | -0.34 | 0.939× | 0.941× | 0.961× | 4.591× | 24/24 | -7.30 | 0 / 0 / 0 |
| Users by language | 18.29 | +1.04 | 1.072× | 1.042× | 1.064× | 2.793× | 21/24 | -7.65 | 0 / 0 / 0 |
| Top titles by users | 127.67 | +8.82 | 1.072× | 1.066× | 1.067× | 2.241× | 17/24 | -14.25 | 0 / 0 / 2 |
| Referer contains www. | 33.47 | -1.28 | 1.013× | 0.928× | 0.961× | 2.865× | 22/24 | -14.94 | 0 / 0 / 0 |

## Expanded 18 · [control-copy](controllists47.md) · 24 passes

The two reader binaries are byte-identical.

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.105× | 0.985× | 1.068× | 14/24 | 1.012× | +229.09 | 1.888× | 2.075× | 11 → 13 | -123.48 | 345 / 351 / 357 |
| None observed | 12 | 1.235× | 1.010× | 1.127× | 19/24 | 1.220× | +241.99 | 1.886× | 2.290× | 10 → 16 | -240.76 | 226 / 231 / 241 |
| Prefetch | 2 | 1.356× | 1.139× | 1.206× | 17/24 | 1.166× | +107.26 | 1.515× | 1.666× | 5 → 7 | +113.76 | 29 / 31 / 21 |
| Index | 2 | 0.876× | 1.012× | 0.937× | 11/24 | 0.926× | -31.48 | 1.867× | 1.761× | 9 → 9 | +47.89 | 48 / 48 / 47 |
| Offsets + Index + Prefetch | 1 | 0.926× | 1.062× | 1.000× | 12/24 | 1.004× | -0.02 | 2.433× | 2.382× | 14 → 16 | -126.03 | 19 / 17 / 24 |
| Offsets + Prefetch | 1 | 1.024× | 0.431× | 0.863× | 9/24 | 0.841× | -64.95 | 2.146× | 1.667× | 13 → 7 | +70.03 | 23 / 24 / 24 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **None observed** · NYC taxi, Hits regions, SF10 lineitem, Q2 count, Q8 grouped count, URL nonempty, Title nonempty, Model nonempty, Q37 URL ranking, Q38 Title ranking, Q5 distinct users, Q21 URL contains
* **Prefetch** · Q6 distinct phrases, Q13 phrase ranking
* **Index** · Q9 distinct users by region, Q11 distinct users by model
* **Offsets + Index + Prefetch** · Q14 distinct users by phrase
* **Offsets + Prefetch** · Q15 engine and phrase ranking

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q6 distinct phrases | 321.83 | +11.00 | 1.242× | 0.979× | 1.024× | 1.644× | 6/24 | +72.02 | 17 / 16 / 9 |
| Q15 engine and phrase ranking | 502.13 | -64.95 | 1.024× | 0.431× | 0.841× | 1.667× | 7/24 | +70.03 | 23 / 24 / 24 |
| Q13 phrase ranking | 356.56 | +67.89 | 1.330× | 1.198× | 1.221× | 1.686× | 9/24 | +59.89 | 12 / 15 / 12 |
| Q9 distinct users by region | 380.75 | -13.50 | 0.846× | 0.979× | 0.961× | 1.678× | 6/24 | +57.44 | 24 / 24 / 23 |
| Title nonempty | 82.29 | +7.20 | 1.203× | 0.899× | 1.096× | 1.823× | 9/24 | +7.28 | 23 / 24 / 24 |
| Model nonempty | 2.01 | -0.16 | 1.045× | 0.834× | 1.020× | 3.410× | 21/24 | -1.34 | 22 / 23 / 14 |
| Hits regions | 8.64 | +0.13 | 0.954× | 1.107× | 1.041× | 2.637× | 18/24 | -2.15 | 20 / 19 / 24 |
| Q37 URL ranking | 40.20 | -1.69 | 1.167× | 0.783× | 1.023× | 2.255× | 15/24 | -3.98 | 13 / 15 / 21 |
| Q38 Title ranking | 15.75 | +0.24 | 1.036× | 1.007× | 1.025× | 2.709× | 19/24 | -5.05 | 22 / 23 / 23 |
| NYC taxi | 44.49 | -1.51 | 0.796× | 1.293× | 0.964× | 2.474× | 19/24 | -6.26 | 22 / 22 / 24 |
| Q11 distinct users by model | 90.90 | +6.55 | 1.216× | 0.995× | 0.892× | 2.179× | 14/24 | -6.65 | 24 / 24 / 24 |
| SF10 lineitem | 130.80 | +29.77 | 1.305× | 0.940× | 0.987× | 2.203× | 13/24 | -9.80 | 23 / 24 / 24 |
| Q2 count | 6.38 | +0.49 | 1.152× | 0.939× | 1.012× | 6.966× | 24/24 | -16.03 | 11 / 12 / 12 |
| Q8 grouped count | 5.65 | -0.51 | 1.052× | 0.744× | 0.922× | 12.076× | 24/24 | -23.22 | 9 / 9 / 15 |
| URL nonempty | 38.84 | +2.01 | 1.078× | 1.036× | 0.953× | 4.598× | 16/24 | -25.76 | 23 / 24 / 24 |
| Q5 distinct users | 174.35 | +16.65 | 1.152× | 1.027× | 1.114× | 2.803× | 18/24 | -47.78 | 14 / 12 / 12 |
| Q21 URL contains | 973.06 | +113.64 | 1.158× | 1.012× | 1.300× | 2.316× | 17/24 | -125.65 | 24 / 24 / 24 |
| Q14 distinct users by phrase | 664.10 | -0.02 | 0.926× | 1.062× | 1.004× | 2.382× | 16/24 | -126.03 | 19 / 17 / 24 |

## Expanded 18 · [direct-index](directlists48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 0.991× | 1.126× | 1.045× | 15/24 | 1.069× | +219.03 | 1.729× | 1.969× | 8 → 11 | +62.89 | 347 / 338 / 350 |
| None observed | 12 | 0.885× | 0.990× | 0.931× | 10/24 | 0.947× | -106.17 | 2.226× | 2.043× | 16 → 13 | -36.48 | 227 / 224 / 237 |
| Prefetch | 2 | 1.047× | 1.451× | 1.136× | 13/24 | 1.093× | +105.60 | 1.556× | 1.543× | 7 → 9 | +174.35 | 33 / 28 / 18 |
| Index | 2 | 1.214× | 1.275× | 1.246× | 15/24 | 1.269× | +84.15 | 1.427× | 1.766× | 7 → 9 | +45.09 | 47 / 47 / 47 |
| Offsets + Index + Prefetch | 1 | 1.158× | 0.997× | 1.072× | 14/24 | 1.110× | +41.77 | 1.821× | 2.150× | 9 → 14 | -40.58 | 16 / 15 / 24 |
| Offsets + Prefetch | 1 | 1.082× | 0.909× | 0.939× | 10/24 | 0.941× | -31.53 | 1.685× | 1.643× | 9 → 8 | +91.05 | 24 / 24 / 24 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **None observed** · NYC taxi, Hits regions, SF10 lineitem, Q2 count, Q8 grouped count, URL nonempty, Title nonempty, Model nonempty, Q37 URL ranking, Q38 Title ranking, Q5 distinct users, Q21 URL contains
* **Prefetch** · Q6 distinct phrases, Q13 phrase ranking
* **Index** · Q9 distinct users by region, Q11 distinct users by model
* **Offsets + Index + Prefetch** · Q14 distinct users by phrase
* **Offsets + Prefetch** · Q15 engine and phrase ranking

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q6 distinct phrases | 433.83 | -14.49 | 1.044× | 0.948× | 1.048× | 1.223× | 5/24 | +166.22 | 15 / 14 / 7 |
| Q15 engine and phrase ranking | 513.06 | -31.53 | 1.082× | 0.909× | 0.941× | 1.643× | 8/24 | +91.05 | 24 / 24 / 24 |
| Q9 distinct users by region | 345.75 | +67.47 | 1.241× | 1.302× | 1.302× | 1.692× | 9/24 | +46.48 | 24 / 24 / 23 |
| Q13 phrase ranking | 383.92 | +107.68 | 1.272× | 1.891× | 1.296× | 1.788× | 10/24 | +36.72 | 18 / 14 / 11 |
| SF10 lineitem | 139.19 | +12.31 | 1.131× | 0.997× | 1.061× | 1.633× | 9/24 | +20.87 | 21 / 24 / 24 |
| Title nonempty | 102.52 | -17.30 | 0.667× | 1.238× | 0.849× | 1.560× | 6/24 | +19.17 | 23 / 24 / 24 |
| Q37 URL ranking | 38.44 | -1.11 | 1.007× | 0.967× | 0.915× | 1.982× | 12/24 | +0.30 | 14 / 17 / 19 |
| Hits regions | 7.39 | +0.96 | 1.215× | 1.019× | 0.973× | 2.020× | 12/24 | -0.07 | 19 / 20 / 24 |
| Model nonempty | 1.90 | +0.10 | 1.010× | 1.276× | 0.987× | 3.436× | 19/24 | -1.38 | 22 / 20 / 16 |
| Q38 Title ranking | 16.72 | -1.12 | 0.912× | 1.200× | 0.959× | 2.383× | 18/24 | -3.87 | 21 / 21 / 24 |
| NYC taxi | 40.36 | +7.08 | 1.303× | 1.151× | 0.935× | 2.528× | 15/24 | -7.19 | 21 / 20 / 24 |
| URL nonempty | 45.87 | +1.86 | 0.909× | 1.367× | 0.970× | 2.289× | 15/24 | -7.99 | 24 / 23 / 24 |
| Q11 distinct users by model | 72.06 | +13.61 | 1.279× | 0.900× | 1.063× | 2.324× | 14/24 | -13.43 | 23 / 23 / 24 |
| Q2 count | 7.13 | -0.63 | 1.019× | 0.848× | 0.942× | 6.366× | 24/24 | -14.52 | 14 / 13 / 12 |
| Q5 distinct users | 189.49 | -36.93 | 0.842× | 0.764× | 0.699× | 2.208× | 14/24 | -17.63 | 16 / 11 / 8 |
| Q8 grouped count | 4.62 | +0.07 | 1.041× | 0.949× | 0.981× | 11.828× | 24/24 | -24.67 | 8 / 7 / 14 |
| Q21 URL contains | 1155.49 | -81.83 | 0.915× | 1.018× | 1.076× | 2.037× | 12/24 | -26.75 | 24 / 24 / 24 |
| Q14 distinct users by phrase | 484.23 | +41.77 | 1.158× | 0.997× | 1.110× | 2.150× | 14/24 | -40.58 | 16 / 15 / 24 |

## Expanded 18 · [direct-index-next](prefetchlists48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.134× | 1.581× | 1.214× | 19/24 | 1.265× | +790.61 | 1.747× | 2.391× | 10 → 17 | -945.84 | 339 / 338 / 353 |
| None observed | 12 | 1.174× | 1.359× | 1.268× | 16/24 | 1.308× | +343.03 | 1.832× | 2.258× | 11 → 16 | -198.17 | 215 / 216 / 239 |
| Prefetch | 2 | 1.222× | 1.316× | 1.269× | 16/24 | 1.283× | +187.01 | 1.368× | 1.593× | 8 → 8 | +121.31 | 34 / 32 / 18 |
| Index | 2 | 1.444× | 1.464× | 1.456× | 20/24 | 1.365× | +149.74 | 1.560× | 2.077× | 7 → 13 | -12.03 | 46 / 48 / 48 |
| Offsets + Index + Prefetch | 1 | 0.908× | 1.883× | 1.304× | 18/24 | 1.341× | +152.99 | 2.243× | 2.701× | 15 → 19 | -191.01 | 20 / 18 / 24 |
| Offsets + Prefetch | 1 | 1.081× | 1.648× | 1.204× | 15/24 | 1.164× | +102.87 | 1.843× | 2.021× | 11 → 12 | -9.31 | 24 / 24 / 24 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **None observed** · NYC taxi, Hits regions, SF10 lineitem, Q2 count, Q8 grouped count, URL nonempty, Title nonempty, Model nonempty, Q37 URL ranking, Q38 Title ranking, Q5 distinct users, Q21 URL contains
* **Prefetch** · Q6 distinct phrases, Q13 phrase ranking
* **Index** · Q9 distinct users by region, Q11 distinct users by model
* **Offsets + Index + Prefetch** · Q14 distinct users by phrase
* **Offsets + Prefetch** · Q15 engine and phrase ranking

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q13 phrase ranking | 338.57 | +75.86 | 1.145× | 1.553× | 1.312× | 1.600× | 8/24 | +68.20 | 16 / 16 / 10 |
| Q6 distinct phrases | 301.05 | +26.29 | 1.162× | 1.102× | 1.142× | 1.582× | 8/24 | +51.11 | 18 / 16 / 8 |
| Title nonempty | 126.13 | -9.59 | 0.898× | 0.896× | 1.136× | 1.474× | 8/24 | +37.73 | 20 / 22 / 23 |
| Q9 distinct users by region | 301.52 | +125.91 | 1.469× | 1.375× | 1.329× | 1.810× | 11/24 | +26.92 | 23 / 24 / 24 |
| Hits regions | 10.02 | +0.24 | 0.873× | 1.100× | 1.050× | 2.034× | 12/24 | -0.23 | 18 / 18 / 24 |
| Model nonempty | 1.85 | +0.42 | 1.245× | 1.249× | 1.168× | 3.916× | 21/24 | -1.74 | 18 / 21 / 14 |
| Q37 URL ranking | 37.01 | +4.66 | 1.095× | 1.167× | 1.026× | 2.244× | 14/24 | -4.33 | 16 / 13 / 20 |
| Q38 Title ranking | 18.66 | +0.50 | 0.991× | 1.054× | 1.046× | 2.620× | 20/24 | -6.60 | 22 / 21 / 23 |
| NYC taxi | 43.62 | +2.46 | 0.968× | 1.090× | 1.101× | 2.537× | 17/24 | -9.22 | 21 / 21 / 24 |
| Q15 engine and phrase ranking | 497.04 | +102.87 | 1.081× | 1.648× | 1.164× | 2.021× | 12/24 | -9.31 | 24 / 24 / 24 |
| Q11 distinct users by model | 68.04 | +16.68 | 1.104× | 1.624× | 1.270× | 2.380× | 19/24 | -12.55 | 23 / 24 / 24 |
| URL nonempty | 39.53 | -4.67 | 0.957× | 0.772× | 0.910× | 3.298× | 18/24 | -17.45 | 21 / 22 / 24 |
| SF10 lineitem | 125.64 | +6.27 | 1.051× | 1.106× | 1.186× | 2.346× | 13/24 | -17.98 | 20 / 21 / 24 |
| Q2 count | 6.14 | -0.18 | 0.931× | 1.024× | 0.951× | 7.559× | 24/24 | -17.99 | 13 / 12 / 11 |
| Q8 grouped count | 4.07 | +0.03 | 0.837× | 1.120× | 1.029× | 13.417× | 24/24 | -23.98 | 7 / 9 / 15 |
| Q5 distinct users | 166.10 | +15.24 | 1.067× | 1.250× | 1.073× | 3.354× | 17/24 | -86.75 | 15 / 12 / 13 |
| Q14 distinct users by phrase | 494.02 | +152.99 | 0.908× | 1.883× | 1.341× | 2.701× | 19/24 | -191.01 | 20 / 18 / 24 |
| Q21 URL contains | 1004.45 | +217.04 | 1.175× | 1.492× | 1.358× | 2.677× | 16/24 | -234.32 | 24 / 24 / 24 |

## Expanded 18 · [channel-fresh](freshlists47.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.066× | 1.149× | 1.149× | 15/24 | 1.123× | +490.39 | 1.955× | 2.076× | 10 → 14 | -171.05 | 350 / 359 / 367 |
| None observed | 12 | 1.095× | 1.187× | 1.141× | 16/24 | 1.224× | +218.60 | 2.173× | 2.452× | 15 → 17 | -447.89 | 227 / 240 / 245 |
| Prefetch | 2 | 1.404× | 1.167× | 1.291× | 15/24 | 1.295× | +188.84 | 1.629× | 1.786× | 5 → 9 | +83.10 | 34 / 29 / 26 |
| Index | 2 | 1.047× | 0.981× | 0.991× | 11/24 | 1.003× | -7.85 | 1.469× | 1.907× | 8 → 11 | +15.51 | 48 / 47 / 48 |
| Offsets + Index + Prefetch | 1 | 0.723× | 1.171× | 0.868× | 11/24 | 0.873× | -68.02 | 2.070× | 2.078× | 12 → 12 | -20.44 | 17 / 19 / 24 |
| Offsets + Prefetch | 1 | 1.132× | 0.984× | 1.002× | 12/24 | 0.994× | +0.88 | 1.755× | 1.838× | 10 → 10 | +61.67 | 24 / 24 / 24 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **None observed** · NYC taxi, Hits regions, SF10 lineitem, Q2 count, Q8 grouped count, URL nonempty, Title nonempty, Model nonempty, Q37 URL ranking, Q38 Title ranking, Q5 distinct users, Q21 URL contains
* **Prefetch** · Q6 distinct phrases, Q13 phrase ranking
* **Index** · Q9 distinct users by region, Q11 distinct users by model
* **Offsets + Index + Prefetch** · Q14 distinct users by phrase
* **Offsets + Prefetch** · Q15 engine and phrase ranking

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q15 engine and phrase ranking | 630.61 | +0.88 | 1.132× | 0.984× | 0.994× | 1.838× | 10/24 | +61.67 | 24 / 24 / 24 |
| Q6 distinct phrases | 346.04 | +36.44 | 1.684× | 0.934× | 1.142× | 1.693× | 8/24 | +45.24 | 18 / 14 / 14 |
| Q13 phrase ranking | 361.19 | +44.38 | 0.987× | 1.277× | 1.075× | 1.864× | 11/24 | +25.71 | 16 / 15 / 12 |
| Q9 distinct users by region | 342.62 | +4.54 | 1.221× | 0.974× | 1.066× | 1.928× | 12/24 | +11.95 | 24 / 24 / 24 |
| SF10 lineitem | 143.89 | +14.79 | 1.045× | 1.190× | 1.273× | 1.876× | 11/24 | +9.31 | 23 / 24 / 24 |
| Q11 distinct users by model | 93.97 | -8.48 | 0.815× | 1.026× | 0.958× | 1.912× | 12/24 | +5.04 | 24 / 23 / 24 |
| Title nonempty | 78.87 | +33.30 | 1.217× | 1.598× | 1.070× | 1.898× | 11/24 | +3.89 | 23 / 24 / 24 |
| Hits regions | 7.37 | +0.04 | 1.167× | 0.989× | 1.022× | 2.241× | 16/24 | -0.90 | 21 / 23 / 24 |
| Model nonempty | 1.73 | +0.25 | 1.175× | 1.023× | 1.019× | 3.852× | 23/24 | -1.69 | 21 / 22 / 17 |
| Q37 URL ranking | 38.30 | +3.15 | 1.121× | 1.058× | 1.041× | 2.358× | 17/24 | -5.81 | 15 / 17 / 18 |
| Q38 Title ranking | 17.42 | -0.73 | 1.074× | 0.904× | 0.922× | 2.778× | 21/24 | -7.11 | 20 / 22 / 24 |
| NYC taxi | 51.31 | -5.98 | 0.787× | 0.911× | 1.043× | 2.501× | 16/24 | -12.47 | 22 / 24 / 24 |
| URL nonempty | 34.34 | +8.32 | 1.392× | 1.246× | 1.496× | 3.103× | 17/24 | -16.94 | 23 / 24 / 24 |
| Q14 distinct users by phrase | 679.20 | -68.02 | 0.723× | 1.171× | 0.873× | 2.078× | 12/24 | -20.44 | 17 / 19 / 24 |
| Q8 grouped count | 4.43 | +1.33 | 1.221× | 1.278× | 1.332× | 10.444× | 24/24 | -20.52 | 6 / 8 / 14 |
| Q2 count | 5.68 | +0.52 | 1.256× | 1.116× | 1.057× | 9.326× | 23/24 | -21.24 | 13 / 12 / 12 |
| Q5 distinct users | 180.77 | +15.72 | 1.702× | 0.951× | 1.126× | 2.460× | 18/24 | -34.64 | 16 / 16 / 16 |
| Q21 URL contains | 1103.73 | +111.74 | 1.071× | 1.149× | 1.185× | 2.657× | 17/24 | -337.98 | 24 / 24 / 24 |

## Other 14 · [direct-index-next](alternate-again48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 1.076× | 1.072× | 1.072× | 16/24 | 1.107× | +45.18 | 1.669× | 1.862× | 6 → 8 | +38.41 | 4 / 3 / 3 |
| Index | 4 | 1.022× | 1.056× | 1.032× | 18/24 | 1.033× | +2.02 | 2.150× | 2.310× | 18 → 21 | -9.36 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 0.963× | 1.024× | 1.012× | 13/24 | 1.020× | +1.47 | 2.183× | 2.197× | 17 → 17 | -11.79 | 0 / 0 / 3 |
| Queue guard only | 3 | 1.026× | 1.144× | 1.125× | 18/24 | 1.117× | +5.81 | 1.189× | 1.351× | 0 → 1 | +13.92 | 1 / 1 / 0 |
| Offsets + Prefetch | 1 | 1.164× | 1.092× | 1.139× | 17/24 | 1.164× | +15.31 | 1.070× | 1.142× | 0 → 0 | +42.47 | 1 / 1 / 0 |
| Prefetch | 2 | 1.089× | 0.990× | 1.008× | 13/24 | 1.012× | +1.57 | 1.233× | 1.408× | 1 → 0 | +48.46 | 2 / 1 / 0 |
| None observed | 3 | 1.093× | 0.996× | 1.024× | 16/24 | 1.036× | +1.05 | 3.295× | 3.377× | 23 → 24 | -29.64 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 101.59 | +15.31 | 1.164× | 1.092× | 1.164× | 1.142× | 0/24 | +42.47 | 1 / 1 / 0 |
| Distinct original URLs | 81.39 | +7.93 | 1.125× | 1.073× | 1.038× | 1.207× | 1/24 | +27.76 | 1 / 0 / 0 |
| Distinct titles | 84.78 | -1.33 | 0.984× | 0.987× | 0.986× | 1.564× | 4/24 | +18.86 | 1 / 1 / 0 |
| Minor version and OS | 25.42 | +1.30 | 0.952× | 1.075× | 1.025× | 1.110× | 0/24 | +11.41 | 0 / 0 / 0 |
| Country and OS | 18.18 | +4.00 | 1.128× | 1.261× | 1.099× | 1.442× | 4/24 | +5.09 | 0 / 0 / 0 |
| Users by campaign source | 7.86 | +0.15 | 1.014× | 1.019× | 1.013× | 1.628× | 4/24 | +1.47 | 0 / 0 / 0 |
| Distinct campaigns | 1.99 | -0.00 | 1.090× | 0.988× | 1.057× | 3.659× | 24/24 | -1.70 | 1 / 1 / 0 |
| Users by agent | 17.56 | +0.16 | 0.993× | 1.027× | 1.022× | 2.220× | 19/24 | -1.95 | 0 / 0 / 0 |
| Users by language | 18.80 | +1.54 | 1.009× | 1.119× | 1.064× | 2.381× | 22/24 | -3.83 | 0 / 0 / 0 |
| Distinct client addresses | 9.56 | +0.43 | 1.091× | 1.031× | 1.051× | 2.877× | 24/24 | -4.04 | 0 / 0 / 0 |
| Users by OS | 17.45 | +1.00 | 1.213× | 1.055× | 1.051× | 2.477× | 19/24 | -4.09 | 0 / 0 / 0 |
| Original URL starts with https:// | 5.15 | -0.00 | 1.082× | 0.982× | 1.021× | 4.941× | 23/24 | -8.62 | 0 / 0 / 0 |
| Top titles by users | 124.52 | +1.47 | 0.963× | 1.024× | 1.020× | 2.197× | 17/24 | -11.79 | 0 / 0 / 3 |
| Referer contains www. | 29.43 | +0.48 | 1.045× | 1.003× | 1.023× | 3.190× | 24/24 | -17.81 | 0 / 0 / 0 |

## Other 14 · [direct-index-quiet](alternate-quiet48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 1.079× | 0.993× | 1.013× | 14/24 | 1.005× | +6.58 | 1.744× | 1.755× | 5 → 7 | +64.76 | 0 / 0 / 3 |
| Index | 4 | 0.971× | 1.013× | 0.999× | 12/24 | 1.024× | -0.06 | 2.116× | 2.148× | 16 → 16 | -4.94 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 1.071× | 1.011× | 1.025× | 14/24 | 1.028× | +2.81 | 2.110× | 2.234× | 16 → 16 | -14.24 | 0 / 0 / 1 |
| Queue guard only | 3 | 1.062× | 0.996× | 1.051× | 15/24 | 1.064× | +2.16 | 1.200× | 1.238× | 1 → 1 | +17.49 | 0 / 0 / 1 |
| Offsets + Prefetch | 1 | 0.997× | 1.006× | 1.006× | 12/24 | 1.009× | +0.43 | 1.037× | 1.074× | 0 → 0 | +45.39 | 0 / 0 / 1 |
| Prefetch | 2 | 1.050× | 0.981× | 0.992× | 11/24 | 1.001× | -1.24 | 1.405× | 1.390× | 2 → 2 | +47.69 | 0 / 0 / 0 |
| None observed | 3 | 1.127× | 1.017× | 1.047× | 17/24 | 1.049× | +2.04 | 3.309× | 3.536× | 22 → 24 | -32.81 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 102.44 | +0.43 | 0.997× | 1.006× | 1.009× | 1.074× | 0/24 | +45.39 | 0 / 0 / 1 |
| Distinct original URLs | 75.19 | -0.92 | 0.975× | 0.986× | 0.977× | 1.256× | 0/24 | +26.62 | 0 / 0 / 0 |
| Distinct titles | 83.85 | +1.75 | 1.093× | 0.994× | 1.007× | 1.515× | 3/24 | +19.83 | 0 / 0 / 0 |
| Minor version and OS | 23.23 | -0.56 | 1.043× | 0.939× | 0.980× | 1.018× | 1/24 | +11.47 | 0 / 0 / 1 |
| Country and OS | 18.97 | +1.38 | 1.086× | 1.016× | 1.000× | 1.363× | 0/24 | +6.03 | 0 / 0 / 0 |
| Users by campaign source | 9.01 | -0.27 | 0.972× | 0.967× | 0.971× | 1.415× | 1/24 | +2.76 | 0 / 0 / 0 |
| Users by OS | 18.44 | -0.57 | 0.969× | 0.970× | 1.012× | 2.154× | 15/24 | -1.28 | 0 / 0 / 0 |
| Users by agent | 18.02 | +0.21 | 0.957× | 1.034× | 1.000× | 2.169× | 13/24 | -1.42 | 0 / 0 / 0 |
| Distinct campaigns | 1.84 | +0.06 | 1.051× | 1.020× | 1.047× | 3.651× | 24/24 | -1.51 | 0 / 0 / 0 |
| Users by language | 18.73 | +0.56 | 1.010× | 1.048× | 1.046× | 2.384× | 16/24 | -3.38 | 0 / 0 / 0 |
| Distinct client addresses | 9.50 | +1.09 | 1.209× | 1.019× | 1.079× | 3.155× | 24/24 | -5.47 | 0 / 0 / 0 |
| Original URL starts with https:// | 5.15 | +0.29 | 1.094× | 1.006× | 1.053× | 5.119× | 24/24 | -7.89 | 0 / 0 / 0 |
| Top titles by users | 125.73 | +2.81 | 1.071× | 1.011× | 1.028× | 2.234× | 16/24 | -14.24 | 0 / 0 / 1 |
| Referer contains www. | 28.83 | +1.37 | 1.096× | 1.015× | 1.064× | 3.325× | 24/24 | -19.38 | 0 / 0 / 0 |

## Expanded 18 · [direct-index-next](prefetchagain48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.176× | 1.061× | 1.101× | 16/24 | 1.114× | +404.03 | 1.999× | 2.161× | 12 → 15 | -461.36 | 324 / 337 / 355 |
| None observed | 12 | 1.274× | 1.072× | 1.150× | 14/24 | 1.193× | +306.28 | 2.314× | 2.315× | 16 → 16 | -245.34 | 212 / 216 / 240 |
| Prefetch | 2 | 1.063× | 0.905× | 1.058× | 13/24 | 1.055× | +36.76 | 1.699× | 1.732× | 8 → 10 | +83.73 | 24 / 31 / 20 |
| Index | 2 | 0.957× | 1.424× | 1.210× | 13/24 | 1.162× | +68.10 | 1.761× | 2.026× | 8 → 13 | -4.70 | 46 / 46 / 48 |
| Offsets + Index + Prefetch | 1 | 1.001× | 1.526× | 1.172× | 15/24 | 1.132× | +72.12 | 2.203× | 3.114× | 13 → 18 | -245.43 | 19 / 20 / 23 |
| Offsets + Prefetch | 1 | 0.923× | 1.299× | 0.949× | 10/24 | 0.981× | -30.01 | 1.968× | 1.641× | 12 → 9 | +121.88 | 23 / 24 / 24 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **None observed** · NYC taxi, Hits regions, SF10 lineitem, Q2 count, Q8 grouped count, URL nonempty, Title nonempty, Model nonempty, Q37 URL ranking, Q38 Title ranking, Q5 distinct users, Q21 URL contains
* **Prefetch** · Q6 distinct phrases, Q13 phrase ranking
* **Index** · Q9 distinct users by region, Q11 distinct users by model
* **Offsets + Index + Prefetch** · Q14 distinct users by phrase
* **Offsets + Prefetch** · Q15 engine and phrase ranking

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q15 engine and phrase ranking | 545.24 | -30.01 | 0.923× | 1.299× | 0.981× | 1.641× | 9/24 | +121.88 | 23 / 24 / 24 |
| Q6 distinct phrases | 396.66 | -30.49 | 0.948× | 0.865× | 0.985× | 1.484× | 6/24 | +88.71 | 12 / 16 / 8 |
| Q9 distinct users by region | 324.28 | +38.01 | 0.966× | 1.422× | 1.200× | 1.954× | 11/24 | +6.98 | 22 / 23 / 24 |
| SF10 lineitem | 164.08 | +33.52 | 1.255× | 0.924× | 1.057× | 1.891× | 11/24 | +6.58 | 21 / 20 / 24 |
| NYC taxi | 62.42 | +1.01 | 1.105× | 0.939× | 1.112× | 1.844× | 10/24 | +6.02 | 21 / 19 / 24 |
| Hits regions | 10.63 | +0.70 | 1.173× | 1.040× | 1.013× | 1.950× | 12/24 | +0.19 | 18 / 18 / 24 |
| Model nonempty | 1.83 | +0.00 | 0.916× | 1.170× | 0.975× | 3.652× | 21/24 | -1.47 | 19 / 19 / 15 |
| Title nonempty | 100.82 | +23.86 | 1.244× | 1.267× | 1.015× | 2.096× | 13/24 | -4.51 | 22 / 20 / 24 |
| Q37 URL ranking | 37.42 | +4.19 | 1.221× | 1.084× | 1.142× | 2.271× | 16/24 | -4.88 | 17 / 15 / 21 |
| Q38 Title ranking | 17.28 | +2.44 | 1.118× | 1.141× | 1.023× | 2.880× | 20/24 | -7.11 | 19 / 19 / 22 |
| Q13 phrase ranking | 348.33 | +28.18 | 1.216× | 0.906× | 1.095× | 2.061× | 13/24 | -9.38 | 12 / 15 / 12 |
| URL nonempty | 45.66 | +8.02 | 1.148× | 1.168× | 1.122× | 3.214× | 15/24 | -20.81 | 21 / 21 / 24 |
| Q2 count | 6.67 | +0.03 | 1.097× | 0.898× | 1.039× | 9.733× | 24/24 | -22.44 | 11 / 14 / 11 |
| Q8 grouped count | 4.95 | +0.71 | 1.289× | 0.960× | 1.115× | 11.296× | 24/24 | -26.39 | 4 / 12 / 16 |
| Q11 distinct users by model | 78.08 | +0.34 | 0.969× | 1.380× | 0.995× | 2.641× | 18/24 | -35.00 | 24 / 23 / 24 |
| Q5 distinct users | 209.00 | -14.92 | 1.152× | 0.677× | 1.154× | 2.452× | 17/24 | -41.09 | 15 / 15 / 11 |
| Q21 URL contains | 1085.90 | +234.12 | 1.359× | 1.008× | 1.206× | 2.467× | 17/24 | -218.72 | 24 / 24 / 24 |
| Q14 distinct users by phrase | 525.87 | +72.12 | 1.001× | 1.526× | 1.132× | 3.114× | 18/24 | -245.43 | 19 / 20 / 23 |

## Other 14 · [counter-two](alternate-counter48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 1.063× | 0.964× | 0.990× | 11/24 | 1.015× | -6.18 | 1.624× | 1.660× | 3 → 4 | +103.10 | 0 / 0 / 2 |
| Index | 4 | 1.008× | 0.847× | 0.947× | 10/24 | 0.969× | -3.98 | 1.945× | 2.072× | 10 → 13 | -2.47 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 1.000× | 0.922× | 0.977× | 10/24 | 0.983× | -3.42 | 1.968× | 2.059× | 11 → 14 | -3.99 | 0 / 0 / 2 |
| Queue guard only | 3 | 1.210× | 1.137× | 1.176× | 20/24 | 1.210× | +7.93 | 1.139× | 1.480× | 0 → 0 | +10.54 | 0 / 0 / 0 |
| Offsets + Prefetch | 1 | 1.107× | 0.963× | 1.051× | 14/24 | 1.019× | +5.17 | 0.948× | 1.012× | 0 → 0 | +51.38 | 0 / 0 / 0 |
| Prefetch | 2 | 1.101× | 0.960× | 0.977× | 11/24 | 1.024× | -4.03 | 1.474× | 1.331× | 1 → 2 | +58.96 | 0 / 0 / 0 |
| None observed | 3 | 1.087× | 0.921× | 0.986× | 11/24 | 1.003× | -0.72 | 3.246× | 3.503× | 22 → 23 | -37.61 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 108.48 | +5.17 | 1.107× | 0.963× | 1.019× | 1.012× | 0/24 | +51.38 | 0 / 0 / 0 |
| Distinct original URLs | 87.21 | +1.17 | 1.062× | 0.997× | 1.019× | 1.147× | 1/24 | +34.85 | 0 / 0 / 0 |
| Distinct titles | 99.91 | -6.60 | 1.064× | 0.914× | 0.993× | 1.510× | 4/24 | +23.76 | 0 / 0 / 0 |
| Minor version and OS | 19.84 | +6.02 | 1.372× | 1.293× | 1.333× | 1.243× | 0/24 | +7.44 | 0 / 0 / 0 |
| Country and OS | 18.11 | +1.12 | 1.086× | 1.039× | 1.079× | 1.306× | 0/24 | +6.04 | 0 / 0 / 0 |
| Users by campaign source | 9.36 | +0.36 | 1.043× | 0.989× | 0.994× | 1.392× | 3/24 | +2.66 | 0 / 0 / 0 |
| Users by agent | 21.86 | -1.51 | 0.998× | 0.887× | 0.966× | 2.061× | 13/24 | -0.60 | 0 / 0 / 0 |
| Users by OS | 21.95 | -0.77 | 1.020× | 0.936× | 0.951× | 2.140× | 13/24 | -1.40 | 0 / 0 / 0 |
| Users by language | 22.76 | +0.01 | 1.016× | 0.949× | 1.004× | 2.186× | 15/24 | -1.98 | 0 / 0 / 0 |
| Distinct campaigns | 2.08 | -0.07 | 1.052× | 0.873× | 0.989× | 4.149× | 23/24 | -2.19 | 0 / 0 / 0 |
| Top titles by users | 148.46 | -3.42 | 1.000× | 0.922× | 0.983× | 2.059× | 14/24 | -3.99 | 0 / 0 / 2 |
| Distinct client addresses | 11.34 | +0.13 | 1.077× | 0.972× | 1.027× | 2.907× | 23/24 | -5.25 | 0 / 0 / 0 |
| Original URL starts with https:// | 6.53 | +0.05 | 1.098× | 0.938× | 0.990× | 4.796× | 24/24 | -8.86 | 0 / 0 / 0 |
| Referer contains www. | 33.90 | -1.36 | 1.055× | 0.934× | 0.999× | 3.261× | 23/24 | -23.67 | 0 / 0 / 0 |

## Other 14 · [publish-sign](alternate-sign48.md) · 24 passes

| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 1.053× | 0.995× | 1.028× | 13/24 | 1.004× | +18.05 | 1.670× | 1.691× | 5 → 5 | +86.75 | 0 / 0 / 4 |
| Index | 4 | 0.998× | 1.004× | 1.004× | 12/24 | 1.004× | +0.25 | 2.085× | 2.164× | 15 → 19 | -5.11 | 0 / 0 / 0 |
| Offsets + Index + Prefetch | 1 | 1.029× | 1.002× | 1.015× | 13/24 | 1.009× | +1.93 | 2.030× | 2.045× | 13 → 14 | -3.36 | 0 / 0 / 2 |
| Queue guard only | 3 | 1.029× | 1.004× | 1.004× | 12/24 | 1.013× | +0.23 | 1.213× | 1.288× | 1 → 1 | +15.47 | 0 / 0 / 0 |
| Offsets + Prefetch | 1 | 1.001× | 1.089× | 1.031× | 16/24 | 1.036× | +2.94 | 1.037× | 1.096× | 0 → 0 | +41.91 | 0 / 0 / 2 |
| Prefetch | 2 | 1.048× | 1.078× | 1.068× | 17/24 | 1.043× | +10.14 | 1.285× | 1.402× | 1 → 2 | +47.70 | 0 / 0 / 0 |
| None observed | 3 | 0.982× | 1.066× | 0.995× | 11/24 | 1.008× | -0.20 | 3.157× | 3.171× | 23 → 22 | -28.20 | 0 / 0 / 0 |

Medians across subsets do not add. Hit counts compare v47 → trial.

* **Index** · Users by OS, Users by agent, Users by language, Users by campaign source
* **Offsets + Index + Prefetch** · Top titles by users
* **Queue guard only** · Country and OS, Minor version and OS, Distinct campaigns
* **Offsets + Prefetch** · Original URL and search engine
* **Prefetch** · Distinct original URLs, Distinct titles
* **None observed** · Distinct client addresses, Referer contains www., Original URL starts with https://

| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Original URL and search engine | 93.14 | +2.94 | 1.001× | 1.089× | 1.036× | 1.096× | 0/24 | +41.91 | 0 / 0 / 2 |
| Distinct original URLs | 75.09 | +5.92 | 1.049× | 1.106× | 1.068× | 1.277× | 0/24 | +28.56 | 0 / 0 / 0 |
| Distinct titles | 82.56 | +5.22 | 1.047× | 1.082× | 1.035× | 1.549× | 2/24 | +18.96 | 0 / 0 / 0 |
| Minor version and OS | 23.21 | +0.93 | 1.076× | 0.999× | 1.013× | 1.042× | 1/24 | +10.31 | 0 / 0 / 0 |
| Country and OS | 18.96 | +0.60 | 1.036× | 1.051× | 1.047× | 1.264× | 2/24 | +6.89 | 0 / 0 / 0 |
| Users by campaign source | 8.64 | -0.14 | 0.992× | 0.972× | 0.967× | 1.528× | 4/24 | +1.87 | 0 / 0 / 0 |
| Users by agent | 18.25 | -0.19 | 1.004× | 0.959× | 0.988× | 2.050× | 14/24 | -0.46 | 0 / 0 / 0 |
| Distinct campaigns | 1.86 | +0.07 | 1.068× | 1.026× | 1.025× | 4.045× | 23/24 | -2.05 | 0 / 0 / 0 |
| Users by OS | 18.14 | +0.21 | 0.997× | 1.028× | 1.027× | 2.263× | 19/24 | -2.29 | 0 / 0 / 0 |
| Users by language | 20.05 | -0.77 | 0.982× | 0.944× | 0.989× | 2.335× | 20/24 | -3.27 | 0 / 0 / 0 |
| Top titles by users | 126.89 | +1.93 | 1.029× | 1.002× | 1.009× | 2.045× | 14/24 | -3.36 | 0 / 0 / 2 |
| Distinct client addresses | 10.34 | +0.04 | 0.969× | 1.009× | 1.017× | 2.707× | 22/24 | -3.95 | 0 / 0 / 0 |
| Original URL starts with https:// | 5.67 | +0.10 | 1.007× | 1.056× | 0.994× | 4.714× | 24/24 | -7.37 | 0 / 0 / 0 |
| Referer contains www. | 31.73 | +0.11 | 0.995× | 1.068× | 1.017× | 3.003× | 21/24 | -15.44 | 0 / 0 / 0 |

