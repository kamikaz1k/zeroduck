# Does a second prefetch help?

All five engines ran 40 measured rounds per query across two directions. A and B reverse the order of queries and candidates. The copy and v47 have identical bytes. Off and On differ at only one instruction. Both compute the address, but only On requests the data. Both keep the direct offsets and smaller reducer. Ratios over one favor the denominator. [All calls](quiet48-summary.md) · [Resources](quiet48-io.md)

Changed and Untouched separate the six queries reaching a changed operation from the other twelve. Hint and No hint split the same 18 by whether the secondary prefetch ran in both [untimed checks](paths48.md). The two splits overlap. There is no timing correction for the controls.

## Summed median times in milliseconds

| Queries | Order | v47 | Copy | Off | On | DuckDB | v47 / Copy | v47 / On | Off / On | DuckDB / On |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (18) | A | 2315.67 | 2291.32 | 2265.23 | 2113.19 | 5001.15 | 1.011× | 1.096× | 1.072× | 2.367× |
| All (18) | B | 2230.03 | 2219.35 | 2188.95 | 2168.70 | 4957.80 | 1.005× | 1.028× | 1.009× | 2.286× |
| All (18) | Both | 2283.08 | 2247.51 | 2221.36 | 2140.59 | 4966.68 | 1.016× | 1.067× | 1.038× | 2.320× |
| Changed (6) | A | 1687.67 | 1643.66 | 1601.29 | 1491.28 | 2980.01 | 1.027× | 1.132× | 1.074× | 1.998× |
| Changed (6) | B | 1586.32 | 1582.98 | 1539.83 | 1499.02 | 2831.46 | 1.002× | 1.058× | 1.027× | 1.889× |
| Changed (6) | Both | 1648.93 | 1605.33 | 1574.60 | 1492.46 | 2903.84 | 1.027× | 1.105× | 1.055× | 1.946× |
| Untouched (12) | A | 628.01 | 647.66 | 663.94 | 621.91 | 2021.14 | 0.970× | 1.010× | 1.068× | 3.250× |
| Untouched (12) | B | 643.71 | 636.37 | 649.13 | 669.68 | 2126.34 | 1.012× | 0.961× | 0.969× | 3.175× |
| Untouched (12) | Both | 634.14 | 642.18 | 646.76 | 648.12 | 2062.84 | 0.987× | 0.978× | 0.998× | 3.183× |
| Hint (4) | A | 1390.48 | 1356.67 | 1327.86 | 1228.33 | 2383.80 | 1.025× | 1.132× | 1.081× | 1.941× |
| Hint (4) | B | 1310.23 | 1311.92 | 1284.94 | 1248.83 | 2286.34 | 0.999× | 1.049× | 1.029× | 1.831× |
| Hint (4) | Both | 1363.61 | 1329.90 | 1316.70 | 1237.68 | 2333.09 | 1.025× | 1.102× | 1.064× | 1.885× |
| No hint (14) | A | 925.20 | 934.65 | 937.38 | 884.86 | 2617.35 | 0.990× | 1.046× | 1.059× | 2.958× |
| No hint (14) | B | 919.80 | 907.43 | 904.01 | 919.87 | 2671.46 | 1.014× | 1.000× | 0.983× | 2.904× |
| No hint (14) | Both | 919.47 | 917.60 | 904.66 | 902.91 | 2633.59 | 1.002× | 1.018× | 1.002× | 2.917× |

## Paired ratios

Each ratio is a median of within-round time ratios. CPU uses guest-wide CPU time. A positive millisecond difference is a median saving from the prefetch. Wins compare elapsed time and use every measured round.

| Query | Hint | v47 / Copy | v47 / On | Off / On A | Off / On B | Off / On | CPU off / on | Saved ms | Wins | DuckDB / On |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | No | 1.002× | 0.999× | 0.991× | 0.991× | 0.991× | 0.990× | -0.09 | 17/40 | 2.874× |
| Hits regions | No | 1.051× | 1.023× | 1.015× | 0.957× | 1.002× | 0.981× | +0.01 | 20/40 | 2.089× |
| SF10 lineitem | No | 0.997× | 1.001× | 0.984× | 0.991× | 0.988× | 0.989× | -0.49 | 16/40 | 2.663× |
| Q2 count | No | 1.003× | 1.020× | 0.990× | 0.989× | 0.989× | 0.995× | -0.04 | 17/40 | 7.708× |
| Q8 grouped count | No | 0.991× | 1.021× | 1.002× | 1.029× | 1.013× | 1.012× | +0.04 | 25/40 | 9.397× |
| URL nonempty | No | 1.002× | 1.001× | 1.017× | 1.000× | 1.002× | 0.987× | +0.02 | 23/40 | 4.816× |
| Title nonempty | No | 1.008× | 0.998× | 1.001× | 0.994× | 0.999× | 1.000× | -0.04 | 19/40 | 2.136× |
| Model nonempty | No | 0.990× | 0.988× | 0.972× | 1.021× | 0.998× | 0.997× | -0.00 | 20/40 | 4.341× |
| Q37 URL ranking | No | 0.987× | 0.999× | 0.996× | 0.996× | 0.996× | 1.005× | -0.09 | 20/40 | 2.115× |
| Q38 Title ranking | No | 1.019× | 0.995× | 0.995× | 1.028× | 1.001× | 0.998× | +0.01 | 20/40 | 2.751× |
| Q5 distinct users | No | 0.992× | 0.972× | 1.001× | 0.956× | 0.990× | 0.987× | -1.23 | 18/40 | 2.832× |
| Q6 distinct phrases | Yes | 1.048× | 1.049× | 1.034× | 1.044× | 1.034× | 1.069× | +7.97 | 25/40 | 1.663× |
| Q13 phrase ranking | Yes | 0.983× | 1.052× | 1.050× | 1.059× | 1.055× | 1.071× | +13.37 | 27/40 | 1.620× |
| Q21 URL contains | No | 0.997× | 1.025× | 1.054× | 0.995× | 1.035× | 1.035× | +13.65 | 24/40 | 3.413× |
| Q9 distinct users by region | No | 1.032× | 1.129× | 1.048× | 1.012× | 1.028× | 1.040× | +5.58 | 25/40 | 2.147× |
| Q11 distinct users by model | No | 1.014× | 1.019× | 0.993× | 0.963× | 0.983× | 0.986× | -0.84 | 15/40 | 2.389× |
| Q14 distinct users by phrase | Yes | 1.027× | 1.078× | 1.065× | 1.013× | 1.041× | 1.044× | +13.85 | 23/40 | 2.329× |
| Q15 engine and phrase ranking | Yes | 1.025× | 1.082× | 0.997× | 1.074× | 1.049× | 1.046× | +17.25 | 23/40 | 1.647× |

## Executables

* v47 · `28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e`
* control-copy · `28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e`
* direct-index-quiet · `d63c5de23a76c21ce862514cb1229903510f0439c7998a49653b25e0fb2459ba`
* direct-index-next · `739e9460556b8cd924068f42047c44a28e118538a52e4333a3d6b0adf562690c`
* duckdb · `d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627`
