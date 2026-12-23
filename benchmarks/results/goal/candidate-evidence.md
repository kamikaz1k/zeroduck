# Candidate comparisons with v47

88 reader comparisons over 100 distinct queries and 2,184 reader and query combinations. [All measured cases](candidate-evidence.csv) · [Trial definitions](../../vm/trials48.tsv)

Only completed, registered local Apple VM trials against v47 with balanced predecessors and positions appear here. All underlying audit checks must pass. A and B are the speedups over v47 in two independently measured orders. The same reader can appear in more than one experiment. A positive time saving is the median of v47 time minus candidate time in the same round. CPU covers the whole guest. Reads count calls with guest disk reads, in v47 / DuckDB / candidate order. Peak load is the highest one-minute Mac load observed over the whole experiment. These figures include every measured call and exclude the warmup.

The first table counts changes of at least 1.05× in the same direction in each order. For losses the threshold is the reciprocal. The threshold helps scan the table. It is not a significance test. Even the identical v47 control can move. Only a fresh full-panel comparison can establish the effect of integrating a candidate.

The `read-next` experiment changes only the virtual-mount path. On the local block device it acts as a control. Its local speedups cannot be credited to the hint. The separate [mounted comparison](host48-summary.md) measures the changed path.

The `control-copy` executable is byte-for-byte identical to v47. See the [block comparison](noise48-comparison.md) before attributing small changes to an implementation.

Awaiting complete evidence for vm48, helpers48, ranges48, admit48, once48, plane48, full48, follow48, measure48, last48, gather48, early48, unroll48, quotient48, absent48, stores48, widths48, sources48, lanes48, fold48, stripe48, match48, block48, vector48, twin48.

## Changes in both orders

| Trial | Candidate | Panel cases | Faster | Slower | Other cases | Faster | Slower |
|---|---|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 6 | 0 | 0 | 21 | 0 | 1 |
| [strings47](strings47-summary.md) | compare-lines | 6 | 0 | 0 | 21 | 0 | 1 |
| [active48](active48-summary.md) | active-cache | 3 | 0 | 0 | 17 | 5 | 0 |
| [active48](active48-summary.md) | active-span | 3 | 1 | 0 | 17 | 4 | 0 |
| [span48](span48-summary.md) | pair-raw | 3 | 0 | 0 | 11 | 0 | 0 |
| [span48](span48-summary.md) | pair-span | 3 | 0 | 0 | 11 | 1 | 0 |
| [bank48](bank48-summary.md) | bank-four | 6 | 1 | 0 | 17 | 1 | 0 |
| [bank48](bank48-summary.md) | bank-peek | 6 | 1 | 1 | 17 | 3 | 0 |
| [bank48](bank48-summary.md) | bank-fold | 6 | 0 | 0 | 17 | 3 | 0 |
| [stream48](stream48-summary.md) | stream-direct | 5 | 1 | 1 | 23 | 0 | 0 |
| [stream48](stream48-summary.md) | stream-runs | 5 | 0 | 0 | 23 | 0 | 2 |
| [index48](index48-summary.md) | reduce-index | 3 | 1 | 0 | 17 | 4 | 0 |
| [index48](index48-summary.md) | reduce-offset | 3 | 0 | 0 | 17 | 1 | 1 |
| [read48](read48-summary.md) | read-next | 15 | 2 | 0 | 0 | 0 | 0 |
| [read48](read48-summary.md) | read-ready | 15 | 1 | 0 | 0 | 0 | 0 |
| [starts48](starts48-summary.md) | start-one | 6 | 0 | 1 | 15 | 1 | 4 |
| [starts48](starts48-summary.md) | start-two | 6 | 0 | 0 | 15 | 2 | 2 |
| [ahead48](ahead48-summary.md) | ahead-next | 6 | 0 | 0 | 15 | 2 | 0 |
| [ahead48](ahead48-summary.md) | ahead-two | 6 | 1 | 0 | 15 | 4 | 2 |
| [first48](first48-summary.md) | first-measure | 4 | 1 | 0 | 16 | 2 | 2 |
| [first48](first48-summary.md) | first-check | 4 | 0 | 0 | 16 | 3 | 0 |
| [carry48](carry48-summary.md) | carry-hash | 3 | 0 | 0 | 17 | 0 | 1 |
| [carry48](carry48-summary.md) | carry-plain | 3 | 0 | 0 | 17 | 0 | 0 |
| [late48](late48-summary.md) | first-measure | 4 | 0 | 0 | 16 | 1 | 0 |
| [late48](late48-summary.md) | first-late | 4 | 0 | 0 | 16 | 1 | 0 |
| [late48](late48-summary.md) | first-guide | 4 | 0 | 0 | 16 | 1 | 0 |
| [slots48](slots48-summary.md) | slots-four | 3 | 0 | 0 | 19 | 8 | 1 |
| [slots48](slots48-summary.md) | slots-two | 3 | 0 | 0 | 19 | 8 | 1 |
| [slots48](slots48-summary.md) | slots-one | 3 | 0 | 0 | 19 | 3 | 5 |
| [offset48](offset48-summary.md) | offset-four | 5 | 0 | 0 | 25 | 1 | 1 |
| [offset48](offset48-summary.md) | offset-eight | 5 | 0 | 1 | 25 | 1 | 0 |
| [byteid48](byteid48-summary.md) | id-refs | 4 | 1 | 1 | 24 | 1 | 1 |
| [byteid48](byteid48-summary.md) | id-full | 4 | 1 | 0 | 24 | 0 | 0 |
| [claim48](claim48-summary.md) | claim-base | 8 | 0 | 0 | 16 | 0 | 0 |
| [claim48](claim48-summary.md) | claim-both | 8 | 0 | 0 | 16 | 1 | 0 |
| [cycle48](cycle48-summary.md) | active-cache | 3 | 0 | 0 | 20 | 5 | 0 |
| [cycle48](cycle48-summary.md) | cycle-page | 3 | 0 | 0 | 20 | 5 | 2 |
| [cycle48](cycle48-summary.md) | cycle-probe | 3 | 0 | 0 | 20 | 5 | 0 |
| [marker48](marker48-summary.md) | exact-slim | 5 | 0 | 0 | 26 | 0 | 0 |
| [marker48](marker48-summary.md) | exact-sign | 5 | 0 | 0 | 26 | 0 | 0 |
| [marker48](marker48-summary.md) | exact-dense | 5 | 0 | 0 | 26 | 4 | 0 |
| [noise48](noise48-summary.md) | control-copy | 8 | 0 | 0 | 4 | 0 | 0 |
| [noise48](noise48-summary.md) | stream-direct | 8 | 2 | 0 | 4 | 0 | 0 |
| [repeatindex48](repeatindex48-summary.md) | reduce-index | 3 | 1 | 0 | 17 | 2 | 0 |
| [repeatindex48](repeatindex48-summary.md) | reduce-offset | 3 | 0 | 0 | 17 | 2 | 0 |
| [head48](head48-summary.md) | rank-head | 6 | 0 | 0 | 17 | 0 | 0 |
| [stamp48](stamp48-summary.md) | reduce-index | 3 | 1 | 0 | 17 | 3 | 0 |
| [stamp48](stamp48-summary.md) | stamp-index | 3 | 1 | 0 | 17 | 3 | 0 |
| [stamp48](stamp48-summary.md) | stamp-clear | 3 | 0 | 0 | 17 | 3 | 0 |
| [offsets48](offsets48-summary.md) | stream-direct | 7 | 1 | 0 | 26 | 0 | 1 |
| [offsets48](offsets48-summary.md) | ahead-next | 7 | 2 | 0 | 26 | 2 | 0 |
| [offsets48](offsets48-summary.md) | direct-next | 7 | 2 | 0 | 26 | 2 | 2 |
| [combined48](combined48-summary.md) | stream-direct | 8 | 0 | 0 | 29 | 0 | 0 |
| [combined48](combined48-summary.md) | direct-index | 8 | 1 | 0 | 29 | 3 | 1 |
| [combined48](combined48-summary.md) | direct-index-next | 8 | 0 | 0 | 29 | 3 | 0 |
| [publish48](publish48-summary.md) | publish-first | 5 | 0 | 0 | 30 | 0 | 0 |
| [publish48](publish48-summary.md) | exact-dense | 5 | 0 | 0 | 30 | 3 | 0 |
| [publish48](publish48-summary.md) | publish-dense | 5 | 0 | 0 | 30 | 4 | 0 |
| [neighbor48](neighbor48-summary.md) | neighbor-set | 4 | 0 | 1 | 39 | 1 | 1 |
| [neighbor48](neighbor48-summary.md) | neighbor-wide | 4 | 0 | 0 | 39 | 0 | 2 |
| [neighbor48](neighbor48-summary.md) | neighbor-all | 4 | 0 | 0 | 39 | 4 | 5 |
| [counter48](counter48-summary.md) | counter-wide | 8 | 0 | 0 | 16 | 0 | 1 |
| [counter48](counter48-summary.md) | counter-half | 8 | 1 | 1 | 16 | 0 | 1 |
| [counter48](counter48-summary.md) | counter-two | 8 | 1 | 0 | 16 | 1 | 1 |
| [quiet48](quiet48-summary.md) | control-copy | 18 | 0 | 0 | 0 | 0 | 0 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 18 | 1 | 0 | 0 | 0 | 0 |
| [quiet48](quiet48-summary.md) | direct-index-next | 18 | 2 | 0 | 0 | 0 | 0 |
| [presence48](presence48-summary.md) | exact-sign | 5 | 0 | 0 | 26 | 1 | 0 |
| [presence48](presence48-summary.md) | publish-sign | 5 | 1 | 0 | 26 | 0 | 0 |
| [presence48](presence48-summary.md) | publish-dense | 5 | 0 | 0 | 26 | 4 | 0 |
| [fused48](fused48-summary.md) | direct-index-next | 9 | 3 | 0 | 29 | 4 | 2 |
| [fused48](fused48-summary.md) | fused-sign | 9 | 2 | 0 | 29 | 5 | 2 |
| [fused48](fused48-summary.md) | fused-once | 9 | 3 | 0 | 29 | 4 | 2 |
| [append48](append48-summary.md) | append-fall | 3 | 0 | 0 | 17 | 0 | 1 |
| [append48](append48-summary.md) | append-stream | 3 | 0 | 0 | 17 | 0 | 1 |
| [append48](append48-summary.md) | append-ahead | 3 | 0 | 0 | 17 | 0 | 1 |
| [lend48](lend48-summary.md) | lend-one | 5 | 0 | 0 | 16 | 5 | 0 |
| [lend48](lend48-summary.md) | lend-pages | 5 | 0 | 0 | 16 | 5 | 0 |
| [lend48](lend48-summary.md) | lend-soon | 5 | 0 | 0 | 16 | 5 | 0 |
| [share48](share48-summary.md) | share-one | 3 | 0 | 0 | 20 | 1 | 0 |
| [share48](share48-summary.md) | share-groups | 3 | 0 | 0 | 20 | 2 | 0 |
| [share48](share48-summary.md) | share-soon | 3 | 0 | 0 | 20 | 1 | 0 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 9 | 1 | 0 | 18 | 1 | 2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 9 | 0 | 0 | 18 | 4 | 0 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 9 | 3 | 0 | 18 | 5 | 2 |
| [manyhelper48](manyhelper48-summary.md) | direct-index-next | 3 | 0 | 0 | 15 | 0 | 2 |
| [manyhelper48](manyhelper48-summary.md) | direct-lend | 3 | 0 | 0 | 15 | 4 | 2 |
| [manyhelper48](manyhelper48-summary.md) | direct-pages | 3 | 0 | 0 | 15 | 5 | 2 |

## Q6 distinct phrases

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 0.905× | 1.037× | -8.17 | 0.97× | 1.55× | 0/1/1 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 0.993× | 1.049× | +5.89 | 1.01× | 1.58× | 0/1/2 | 19.1 |
| [bank48](bank48-summary.md) | bank-four | 1.036× | 0.949× | -4.36 | 0.98× | 1.50× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 1.017× | 1.029× | +7.16 | 1.04× | 1.65× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 0.947× | 1.027× | +7.12 | 1.03× | 1.54× | 0/0/0 | 134.3 |
| [stream48](stream48-summary.md) | stream-direct | 0.936× | 0.947× | -22.59 | 0.95× | 1.60× | 0/0/0 | 50.4 |
| [stream48](stream48-summary.md) | stream-runs | 0.900× | 1.004× | -9.09 | 0.96× | 1.53× | 0/0/0 | 50.4 |
| [read48](read48-summary.md) | read-next | 1.210× | 1.225× | +60.83 | 1.23× | 1.66× | 0/0/1 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.017× | 1.252× | +35.74 | 1.15× | 1.61× | 0/0/0 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.999× | 0.972× | -5.42 | 0.99× | 1.63× | 0/0/0 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 0.986× | 0.961× | -7.66 | 0.99× | 1.58× | 0/0/0 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 0.995× | 1.100× | +13.66 | 1.06× | 1.68× | 0/0/0 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.010× | 1.040× | +8.97 | 1.04× | 1.80× | 0/0/0 | 39.5 |
| [offset48](offset48-summary.md) | offset-four | 0.972× | 0.989× | -4.52 | 0.98× | 1.55× | 0/0/0 | 17.9 |
| [offset48](offset48-summary.md) | offset-eight | 1.050× | 0.908× | +0.08 | 0.99× | 1.56× | 0/0/0 | 17.9 |
| [claim48](claim48-summary.md) | claim-base | 1.153× | 0.973× | +10.98 | 1.05× | 1.64× | 0/0/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 1.146× | 0.993× | +7.23 | 1.03× | 1.62× | 0/0/0 | 19.5 |
| [marker48](marker48-summary.md) | exact-slim | 1.009× | 0.998× | +2.02 | 0.98× | 1.64× | 7/0/7 | 17.7 |
| [marker48](marker48-summary.md) | exact-sign | 1.027× | 1.026× | +6.14 | 1.02× | 1.63× | 7/0/3 | 17.7 |
| [marker48](marker48-summary.md) | exact-dense | 1.017× | 0.972× | -0.35 | 1.01× | 1.59× | 7/0/7 | 17.7 |
| [noise48](noise48-summary.md) | control-copy | 1.009× | 0.977× | -2.77 | 1.00× | 1.52× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 1.010× | 0.968× | +0.19 | 1.00× | 1.56× | 0/0/0 | 21.7 |
| [head48](head48-summary.md) | rank-head | 0.996× | 0.998× | -0.95 | 1.01× | 1.61× | 1/0/2 | 72.5 |
| [offsets48](offsets48-summary.md) | stream-direct | 0.942× | 1.017× | -7.45 | 0.96× | 1.62× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 1.108× | 1.049× | +20.07 | 1.08× | 1.75× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 0.991× | 1.060× | +10.56 | 1.05× | 1.71× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 0.999× | 1.013× | +2.56 | 1.00× | 1.62× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 0.993× | 1.029× | +0.06 | 1.00× | 1.66× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.057× | 1.048× | +13.15 | 1.05× | 1.70× | 0/0/0 | 19.3 |
| [publish48](publish48-summary.md) | publish-first | 0.975× | 1.003× | -0.14 | 0.99× | 1.60× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | exact-dense | 1.021× | 1.082× | +9.02 | 1.04× | 1.66× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | publish-dense | 1.001× | 1.038× | +5.48 | 1.01× | 1.66× | 0/0/0 | 17.3 |
| [neighbor48](neighbor48-summary.md) | neighbor-set | 0.948× | 0.990× | -4.34 | 0.99× | 1.66× | 1/0/2 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-wide | 0.951× | 0.993× | -6.54 | 1.00× | 1.57× | 1/0/1 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-all | 1.012× | 0.985× | -3.06 | 1.00× | 1.64× | 1/0/1 | 36.1 |
| [counter48](counter48-summary.md) | counter-wide | 1.020× | 0.983× | +0.23 | 1.02× | 1.56× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 1.005× | 0.939× | +0.62 | 1.00× | 1.57× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 1.015× | 0.991× | -0.14 | 1.00× | 1.57× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.018× | 1.166× | +11.69 | 1.04× | 1.69× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.998× | 1.073× | +0.47 | 1.01× | 1.60× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.058× | 1.020× | +10.44 | 1.05× | 1.66× | 0/0/0 | 27.6 |
| [presence48](presence48-summary.md) | exact-sign | 1.005× | 1.074× | +14.22 | 1.04× | 1.64× | 0/0/1 | 38.6 |
| [presence48](presence48-summary.md) | publish-sign | 1.093× | 1.107× | +26.00 | 1.10× | 1.70× | 0/0/1 | 38.6 |
| [presence48](presence48-summary.md) | publish-dense | 1.083× | 0.968× | +11.65 | 1.03× | 1.66× | 0/0/1 | 38.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.065× | 1.070× | +15.17 | 1.07× | 1.73× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.120× | 1.059× | +16.98 | 1.07× | 1.79× | 0/0/1 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.025× | 1.110× | +16.10 | 1.08× | 1.76× | 0/0/0 | 21.6 |
| [lend48](lend48-summary.md) | lend-one | 1.037× | 1.090× | +16.18 | 1.07× | 1.67× | 1/0/3 | 46.7 |
| [lend48](lend48-summary.md) | lend-pages | 1.004× | 1.090× | +16.86 | 1.06× | 1.68× | 1/0/4 | 46.7 |
| [lend48](lend48-summary.md) | lend-soon | 0.944× | 1.090× | +6.41 | 1.01× | 1.63× | 1/0/2 | 46.7 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.045× | 1.098× | +13.88 | 1.06× | 1.64× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 1.003× | 1.084× | +4.57 | 1.02× | 1.58× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.079× | 1.057× | +17.62 | 1.08× | 1.61× | 0/0/0 | 25.2 |
| [manyhelper48](manyhelper48-summary.md) | direct-index-next | 1.005× | 1.065× | +14.54 | 1.06× | 1.72× | 4/1/2 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-lend | 1.048× | 1.106× | +22.71 | 1.09× | 1.67× | 4/1/0 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-pages | 1.089× | 1.035× | +14.22 | 1.06× | 1.68× | 4/1/1 | 25.3 |

## Q9 distinct users by region

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [active48](active48-summary.md) | active-cache | 0.928× | 1.002× | -1.98 | 0.97× | 1.88× | 0/0/0 | 16.2 |
| [active48](active48-summary.md) | active-span | 0.949× | 1.015× | +0.85 | 1.00× | 1.93× | 0/0/0 | 16.2 |
| [span48](span48-summary.md) | pair-raw | 0.958× | 0.967× | -7.97 | 0.96× | 1.91× | 0/0/0 | 25.6 |
| [span48](span48-summary.md) | pair-span | 1.070× | 0.929× | -11.38 | 0.98× | 1.91× | 0/0/0 | 25.6 |
| [index48](index48-summary.md) | reduce-index | 1.147× | 1.286× | +28.78 | 1.16× | 2.15× | 0/0/0 | 515.0 |
| [index48](index48-summary.md) | reduce-offset | 0.975× | 1.044× | -1.83 | 0.97× | 1.92× | 0/0/0 | 515.0 |
| [read48](read48-summary.md) | read-next | 1.004× | 1.013× | +1.54 | 1.02× | 1.91× | 6/0/5 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.914× | 0.963× | -12.51 | 0.96× | 1.75× | 6/0/4 | 30.4 |
| [first48](first48-summary.md) | first-measure | 0.998× | 0.966× | -6.31 | 1.00× | 1.94× | 0/0/0 | 13.7 |
| [first48](first48-summary.md) | first-check | 1.008× | 0.959× | -3.87 | 1.01× | 1.90× | 0/0/0 | 13.7 |
| [carry48](carry48-summary.md) | carry-hash | 0.977× | 0.993× | -1.95 | 0.99× | 1.84× | 0/0/1 | 26.1 |
| [carry48](carry48-summary.md) | carry-plain | 0.954× | 0.962× | -8.02 | 0.94× | 1.80× | 0/0/1 | 26.1 |
| [late48](late48-summary.md) | first-measure | 1.015× | 1.013× | +3.17 | 1.01× | 1.91× | 0/0/0 | 29.1 |
| [late48](late48-summary.md) | first-late | 1.038× | 0.943× | +6.87 | 1.03× | 1.94× | 0/0/0 | 29.1 |
| [late48](late48-summary.md) | first-guide | 1.030× | 1.102× | +13.63 | 1.07× | 1.99× | 0/0/0 | 29.1 |
| [slots48](slots48-summary.md) | slots-four | 0.913× | 1.049× | -4.08 | 1.00× | 1.89× | 0/0/0 | 89.9 |
| [slots48](slots48-summary.md) | slots-two | 0.986× | 1.012× | +0.82 | 1.00× | 1.90× | 0/0/0 | 89.9 |
| [slots48](slots48-summary.md) | slots-one | 0.973× | 1.013× | -1.17 | 0.99× | 1.96× | 0/0/0 | 89.9 |
| [claim48](claim48-summary.md) | claim-base | 1.011× | 0.967× | -0.73 | 1.01× | 1.88× | 0/0/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.880× | 0.977× | -20.61 | 0.88× | 1.93× | 0/0/0 | 19.5 |
| [cycle48](cycle48-summary.md) | active-cache | 1.036× | 0.994× | +0.03 | 1.00× | 1.98× | 2/0/2 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-page | 1.001× | 0.969× | -1.82 | 0.98× | 1.89× | 2/0/1 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-probe | 0.930× | 1.017× | -4.64 | 0.97× | 1.94× | 2/0/1 | 65.8 |
| [noise48](noise48-summary.md) | control-copy | 0.999× | 1.032× | +1.13 | 1.01× | 1.88× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 0.983× | 1.031× | +0.17 | 0.99× | 1.89× | 0/0/0 | 21.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-index | 1.096× | 1.044× | +15.42 | 1.04× | 2.07× | 0/0/0 | 26.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-offset | 0.988× | 1.157× | +17.42 | 1.05× | 2.15× | 0/0/0 | 26.7 |
| [stamp48](stamp48-summary.md) | reduce-index | 1.196× | 1.116× | +29.59 | 1.14× | 2.10× | 0/0/0 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-index | 1.239× | 1.085× | +24.52 | 1.10× | 2.02× | 0/0/0 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-clear | 1.179× | 0.943× | +17.26 | 1.08× | 1.96× | 0/0/1 | 33.6 |
| [combined48](combined48-summary.md) | stream-direct | 1.040× | 0.976× | +0.73 | 1.01× | 1.96× | 0/0/1 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 1.211× | 1.092× | +26.85 | 1.14× | 2.14× | 0/0/3 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.155× | 1.028× | +16.10 | 1.07× | 2.05× | 0/0/1 | 19.3 |
| [counter48](counter48-summary.md) | counter-wide | 0.976× | 1.168× | +28.22 | 1.11× | 2.03× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 1.127× | 1.157× | +36.61 | 1.14× | 1.99× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 1.114× | 1.150× | +34.38 | 1.12× | 2.12× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.044× | 1.017× | +6.66 | 1.03× | 1.95× | 1/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.097× | 1.100× | +19.51 | 1.09× | 2.10× | 1/0/1 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.109× | 1.141× | +26.30 | 1.11× | 2.15× | 1/0/2 | 27.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.081× | 1.069× | +15.72 | 1.06× | 2.19× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.015× | 1.125× | +12.09 | 1.05× | 2.19× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.085× | 1.102× | +20.21 | 1.09× | 2.21× | 0/0/0 | 21.6 |
| [append48](append48-summary.md) | append-fall | 1.025× | 1.022× | +4.95 | 1.01× | 1.99× | 0/0/0 | 23.0 |
| [append48](append48-summary.md) | append-stream | 0.958× | 1.014× | -1.58 | 1.01× | 2.01× | 0/0/0 | 23.0 |
| [append48](append48-summary.md) | append-ahead | 0.981× | 0.999× | -1.95 | 0.98× | 1.88× | 0/0/0 | 23.0 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.072× | 1.076× | +15.95 | 1.08× | 2.04× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 1.022× | 1.014× | +2.95 | 1.01× | 1.98× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.224× | 1.059× | +22.61 | 1.12× | 2.15× | 0/0/0 | 25.2 |

## Q13 phrase ranking

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 1.010× | 1.062× | +5.68 | 1.02× | 1.58× | 0/0/1 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 1.055× | 0.994× | +13.45 | 1.02× | 1.61× | 0/0/0 | 19.1 |
| [bank48](bank48-summary.md) | bank-four | 1.056× | 0.907× | -5.81 | 0.99× | 1.78× | 0/0/1 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 1.039× | 1.066× | +15.90 | 1.05× | 1.87× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 0.898× | 0.978× | -11.34 | 0.97× | 1.82× | 0/0/0 | 134.3 |
| [stream48](stream48-summary.md) | stream-direct | 0.804× | 1.065× | -4.85 | 0.94× | 1.44× | 2/1/1 | 50.4 |
| [stream48](stream48-summary.md) | stream-runs | 0.784× | 1.088× | -21.86 | 0.93× | 1.42× | 2/1/0 | 50.4 |
| [read48](read48-summary.md) | read-next | 1.029× | 1.067× | +12.15 | 1.04× | 1.68× | 1/0/3 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.981× | 0.860× | -24.41 | 0.90× | 1.60× | 1/0/3 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.974× | 1.036× | +3.26 | 1.01× | 1.58× | 0/0/0 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 0.957× | 1.059× | +5.40 | 0.98× | 1.62× | 0/0/1 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 0.983× | 1.074× | +18.33 | 1.07× | 1.56× | 1/0/0 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.022× | 1.175× | +35.99 | 1.16× | 1.59× | 1/0/1 | 39.5 |
| [offset48](offset48-summary.md) | offset-four | 1.036× | 1.043× | +9.25 | 1.02× | 1.67× | 1/1/0 | 17.9 |
| [offset48](offset48-summary.md) | offset-eight | 0.999× | 1.018× | +3.14 | 0.99× | 1.68× | 1/1/0 | 17.9 |
| [claim48](claim48-summary.md) | claim-base | 1.022× | 1.070× | +16.18 | 1.03× | 1.63× | 2/0/2 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.993× | 0.967× | -6.62 | 0.97× | 1.64× | 2/0/0 | 19.5 |
| [marker48](marker48-summary.md) | exact-slim | 1.015× | 1.060× | +7.74 | 1.02× | 1.62× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-sign | 0.995× | 1.002× | -0.23 | 1.00× | 1.57× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-dense | 0.995× | 1.021× | +0.60 | 1.00× | 1.56× | 0/0/0 | 17.7 |
| [noise48](noise48-summary.md) | control-copy | 1.016× | 1.019× | +4.64 | 1.02× | 1.52× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 1.011× | 1.023× | +3.85 | 1.01× | 1.50× | 0/0/0 | 21.7 |
| [head48](head48-summary.md) | rank-head | 1.050× | 0.933× | +3.85 | 0.98× | 1.51× | 1/1/1 | 72.5 |
| [offsets48](offsets48-summary.md) | stream-direct | 1.028× | 1.072× | +15.55 | 1.08× | 1.57× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 1.096× | 1.064× | +18.27 | 1.08× | 1.64× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 1.094× | 1.067× | +19.98 | 1.09× | 1.62× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 0.953× | 1.076× | +2.38 | 1.02× | 1.57× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 0.981× | 1.053× | +3.65 | 1.00× | 1.57× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.065× | 1.039× | +15.96 | 1.05× | 1.77× | 0/0/0 | 19.3 |
| [publish48](publish48-summary.md) | publish-first | 0.995× | 1.059× | -0.11 | 1.01× | 1.63× | 1/0/0 | 17.3 |
| [publish48](publish48-summary.md) | exact-dense | 0.956× | 1.076× | +4.76 | 1.03× | 1.59× | 1/0/0 | 17.3 |
| [publish48](publish48-summary.md) | publish-dense | 0.968× | 0.965× | -8.06 | 0.98× | 1.54× | 1/0/1 | 17.3 |
| [neighbor48](neighbor48-summary.md) | neighbor-set | 0.931× | 0.944× | -22.93 | 0.91× | 1.51× | 1/0/0 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-wide | 1.016× | 1.032× | +6.96 | 1.03× | 1.54× | 1/0/1 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-all | 0.950× | 1.006× | -7.83 | 0.98× | 1.60× | 1/0/0 | 36.1 |
| [counter48](counter48-summary.md) | counter-wide | 1.029× | 0.985× | +1.03 | 1.03× | 1.56× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 1.024× | 0.970× | -1.59 | 1.01× | 1.54× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 0.966× | 0.983× | -5.62 | 0.98× | 1.60× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 0.965× | 0.990× | -7.95 | 0.98× | 1.57× | 1/0/1 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.988× | 0.971× | -5.79 | 0.97× | 1.52× | 1/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.053× | 1.042× | +12.62 | 1.04× | 1.62× | 1/0/0 | 27.6 |
| [presence48](presence48-summary.md) | exact-sign | 1.037× | 0.996× | +2.46 | 1.02× | 1.68× | 3/1/2 | 38.6 |
| [presence48](presence48-summary.md) | publish-sign | 0.980× | 1.066× | +3.08 | 1.01× | 1.55× | 3/1/4 | 38.6 |
| [presence48](presence48-summary.md) | publish-dense | 0.975× | 1.021× | -0.11 | 1.00× | 1.63× | 3/1/4 | 38.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.060× | 0.869× | -20.31 | 0.95× | 1.63× | 2/0/1 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 0.999× | 1.006× | +1.47 | 1.00× | 1.70× | 2/0/1 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.076× | 1.080× | +18.42 | 1.07× | 1.78× | 2/0/0 | 21.6 |
| [lend48](lend48-summary.md) | lend-one | 1.006× | 0.987× | -0.99 | 0.99× | 1.71× | 0/1/1 | 46.7 |
| [lend48](lend48-summary.md) | lend-pages | 1.074× | 1.018× | +7.10 | 1.03× | 1.84× | 0/1/1 | 46.7 |
| [lend48](lend48-summary.md) | lend-soon | 1.001× | 1.019× | +4.64 | 1.02× | 1.78× | 0/1/1 | 46.7 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.068× | 0.995× | +9.57 | 1.03× | 1.63× | 1/1/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 0.959× | 0.957× | -14.03 | 0.97× | 1.55× | 1/1/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.042× | 1.090× | +14.28 | 1.06× | 1.65× | 1/1/1 | 25.2 |

## Q14 distinct users by phrase

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 1.061× | 0.901× | +3.53 | 1.01× | 2.22× | 3/20/4 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 1.052× | 0.971× | +4.98 | 1.02× | 2.21× | 3/20/3 | 19.1 |
| [active48](active48-summary.md) | active-cache | 0.959× | 1.012× | -2.92 | 0.99× | 2.22× | 0/13/0 | 16.2 |
| [active48](active48-summary.md) | active-span | 1.060× | 1.066× | +27.56 | 1.09× | 2.32× | 0/13/0 | 16.2 |
| [span48](span48-summary.md) | pair-raw | 0.865× | 1.027× | -15.08 | 0.97× | 2.27× | 0/9/0 | 25.6 |
| [span48](span48-summary.md) | pair-span | 0.987× | 1.077× | +26.01 | 1.06× | 2.36× | 0/9/0 | 25.6 |
| [bank48](bank48-summary.md) | bank-four | 1.034× | 0.973× | -3.18 | 0.98× | 2.49× | 2/31/1 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 0.934× | 0.947× | -26.52 | 0.95× | 2.53× | 2/31/2 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 0.955× | 0.905× | -57.96 | 0.91× | 2.25× | 2/31/3 | 134.3 |
| [stream48](stream48-summary.md) | stream-direct | 1.129× | 1.132× | +62.59 | 1.11× | 2.31× | 4/19/5 | 50.4 |
| [stream48](stream48-summary.md) | stream-runs | 0.978× | 1.039× | +2.51 | 1.04× | 2.27× | 4/19/5 | 50.4 |
| [index48](index48-summary.md) | reduce-index | 0.956× | 0.956× | -19.43 | 0.96× | 2.35× | 2/18/0 | 515.0 |
| [index48](index48-summary.md) | reduce-offset | 1.012× | 0.979× | -5.25 | 0.93× | 2.23× | 2/18/4 | 515.0 |
| [read48](read48-summary.md) | read-next | 0.930× | 1.028× | +6.99 | 1.01× | 2.50× | 0/13/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.935× | 1.026× | +5.71 | 1.00× | 2.29× | 0/13/1 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.894× | 1.047× | +4.02 | 1.02× | 2.28× | 3/18/2 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 1.021× | 1.030× | +10.99 | 1.05× | 2.30× | 3/18/3 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 1.028× | 1.082× | +19.65 | 1.05× | 2.34× | 0/21/1 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.057× | 1.171× | +36.32 | 1.11× | 2.42× | 0/21/1 | 39.5 |
| [first48](first48-summary.md) | first-measure | 1.059× | 1.118× | +36.33 | 1.08× | 2.29× | 6/13/6 | 13.7 |
| [first48](first48-summary.md) | first-check | 0.992× | 1.086× | +1.76 | 0.98× | 2.17× | 6/13/8 | 13.7 |
| [carry48](carry48-summary.md) | carry-hash | 1.006× | 0.938× | -7.51 | 0.98× | 2.07× | 4/15/3 | 26.1 |
| [carry48](carry48-summary.md) | carry-plain | 0.973× | 0.984× | -10.43 | 0.97× | 2.25× | 4/15/4 | 26.1 |
| [late48](late48-summary.md) | first-measure | 0.976× | 0.940× | -12.57 | 0.95× | 2.20× | 5/28/4 | 29.1 |
| [late48](late48-summary.md) | first-late | 0.971× | 0.905× | -30.25 | 0.97× | 2.45× | 5/28/5 | 29.1 |
| [late48](late48-summary.md) | first-guide | 1.015× | 0.869× | -1.77 | 0.98× | 2.30× | 5/28/5 | 29.1 |
| [slots48](slots48-summary.md) | slots-four | 0.996× | 0.950× | -1.66 | 0.98× | 2.07× | 11/30/7 | 89.9 |
| [slots48](slots48-summary.md) | slots-two | 0.995× | 0.982× | -1.71 | 1.00× | 2.20× | 11/30/7 | 89.9 |
| [slots48](slots48-summary.md) | slots-one | 0.974× | 1.022× | -2.58 | 0.98× | 2.15× | 11/30/9 | 89.9 |
| [offset48](offset48-summary.md) | offset-four | 1.014× | 0.971× | -6.30 | 0.98× | 2.27× | 1/17/0 | 17.9 |
| [offset48](offset48-summary.md) | offset-eight | 0.838× | 0.925× | -55.81 | 0.88× | 1.92× | 1/17/0 | 17.9 |
| [byteid48](byteid48-summary.md) | id-refs | 0.939× | 0.810× | -40.53 | 0.89× | 2.06× | 0/12/0 | 16.3 |
| [byteid48](byteid48-summary.md) | id-full | 1.020× | 1.046× | +16.69 | 1.04× | 2.32× | 0/12/0 | 16.3 |
| [claim48](claim48-summary.md) | claim-base | 1.026× | 0.965× | +3.16 | 1.02× | 2.28× | 0/13/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.961× | 1.056× | +14.44 | 1.03× | 2.30× | 0/13/0 | 19.5 |
| [cycle48](cycle48-summary.md) | active-cache | 0.908× | 0.997× | -30.85 | 0.94× | 2.23× | 0/30/2 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-page | 0.950× | 1.109× | +20.52 | 1.05× | 2.26× | 0/30/1 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-probe | 0.925× | 0.995× | -8.39 | 0.98× | 2.21× | 0/30/1 | 65.8 |
| [noise48](noise48-summary.md) | control-copy | 0.997× | 1.023× | +1.81 | 1.00× | 2.11× | 4/32/5 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 1.075× | 1.079× | +27.03 | 1.07× | 2.26× | 4/32/4 | 21.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-index | 1.110× | 1.123× | +43.21 | 1.13× | 2.24× | 5/19/4 | 26.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-offset | 0.958× | 1.094× | +7.25 | 1.00× | 2.23× | 5/19/5 | 26.7 |
| [head48](head48-summary.md) | rank-head | 1.067× | 0.924× | +7.95 | 1.04× | 2.04× | 0/17/0 | 72.5 |
| [stamp48](stamp48-summary.md) | reduce-index | 1.007× | 0.912× | -4.66 | 0.97× | 2.31× | 2/30/3 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-index | 0.968× | 1.020× | -2.24 | 1.00× | 2.42× | 2/30/3 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-clear | 0.968× | 0.970× | -12.32 | 0.97× | 2.43× | 2/30/5 | 33.6 |
| [offsets48](offsets48-summary.md) | stream-direct | 1.059× | 1.083× | +23.30 | 1.06× | 2.59× | 3/30/5 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 1.054× | 1.057× | +21.31 | 1.04× | 2.43× | 3/30/6 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 1.155× | 1.058× | +56.03 | 1.16× | 2.62× | 3/30/3 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 1.068× | 0.977× | +4.00 | 1.00× | 2.39× | 2/28/4 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 1.068× | 1.040× | +21.59 | 1.06× | 2.38× | 2/28/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.179× | 1.046× | +57.50 | 1.16× | 2.48× | 2/28/3 | 19.3 |
| [counter48](counter48-summary.md) | counter-wide | 0.920× | 1.030× | -8.95 | 1.00× | 2.47× | 0/29/1 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 0.835× | 0.918× | -55.19 | 0.90× | 2.39× | 0/29/1 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 0.964× | 1.054× | +4.13 | 1.00× | 2.56× | 0/29/1 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.014× | 1.031× | +9.64 | 1.02× | 2.16× | 5/28/4 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.094× | 0.968× | +10.26 | 1.03× | 2.30× | 5/28/5 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.171× | 1.024× | +27.03 | 1.08× | 2.33× | 5/28/3 | 27.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.152× | 1.101× | +42.32 | 1.11× | 2.57× | 2/32/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.060× | 1.094× | +30.75 | 1.08× | 2.27× | 2/32/2 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.116× | 1.066× | +25.52 | 1.07× | 2.53× | 2/32/1 | 21.6 |
| [append48](append48-summary.md) | append-fall | 1.067× | 0.987× | +16.94 | 1.03× | 2.41× | 1/21/0 | 23.0 |
| [append48](append48-summary.md) | append-stream | 1.058× | 1.033× | +16.98 | 1.04× | 2.33× | 1/21/1 | 23.0 |
| [append48](append48-summary.md) | append-ahead | 1.071× | 0.982× | +25.07 | 1.06× | 2.32× | 1/21/0 | 23.0 |
| [share48](share48-summary.md) | share-one | 1.050× | 0.963× | -8.38 | 1.00× | 2.28× | 2/24/4 | 24.4 |
| [share48](share48-summary.md) | share-groups | 0.983× | 0.972× | -9.25 | 0.98× | 2.28× | 2/24/4 | 24.4 |
| [share48](share48-summary.md) | share-soon | 0.965× | 0.981× | -11.03 | 0.96× | 2.22× | 2/24/4 | 24.4 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.229× | 1.043× | +25.20 | 1.10× | 2.51× | 3/33/5 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 1.031× | 0.990× | -0.92 | 0.98× | 2.19× | 3/33/7 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.153× | 1.143× | +56.76 | 1.15× | 2.47× | 3/33/3 | 25.2 |

## Q15 engine and phrase ranking

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 1.072× | 0.997× | +20.92 | 1.02× | 1.69× | 0/0/1 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 1.058× | 1.028× | +19.49 | 1.04× | 1.65× | 0/0/0 | 19.1 |
| [bank48](bank48-summary.md) | bank-four | 1.068× | 1.110× | +35.40 | 1.08× | 1.69× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 1.097× | 1.066× | +35.29 | 1.07× | 1.73× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 1.005× | 0.993× | +2.11 | 1.00× | 1.59× | 0/0/0 | 134.3 |
| [stream48](stream48-summary.md) | stream-direct | 0.991× | 1.012× | -0.77 | 1.02× | 1.61× | 1/0/0 | 50.4 |
| [stream48](stream48-summary.md) | stream-runs | 1.075× | 0.990× | +16.04 | 1.03× | 1.57× | 1/0/0 | 50.4 |
| [read48](read48-summary.md) | read-next | 1.064× | 0.956× | +4.34 | 1.02× | 1.52× | 5/0/4 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.990× | 1.091× | +18.97 | 1.05× | 1.60× | 5/0/4 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.985× | 1.247× | +12.21 | 1.03× | 1.66× | 0/0/0 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 0.979× | 1.146× | +12.50 | 1.02× | 1.63× | 0/0/0 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 1.025× | 1.059× | +12.21 | 1.03× | 1.77× | 0/0/0 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.047× | 1.065× | +20.33 | 1.08× | 1.77× | 0/0/0 | 39.5 |
| [slots48](slots48-summary.md) | slots-four | 0.957× | 1.070× | +6.39 | 1.02× | 1.57× | 0/0/0 | 89.9 |
| [slots48](slots48-summary.md) | slots-two | 1.005× | 1.030× | +5.56 | 1.01× | 1.57× | 0/0/0 | 89.9 |
| [slots48](slots48-summary.md) | slots-one | 0.971× | 1.045× | -1.42 | 0.99× | 1.62× | 0/0/0 | 89.9 |
| [offset48](offset48-summary.md) | offset-four | 0.990× | 0.955× | -8.49 | 0.97× | 1.67× | 2/1/0 | 17.9 |
| [offset48](offset48-summary.md) | offset-eight | 1.007× | 0.935× | -5.91 | 1.00× | 1.59× | 2/1/1 | 17.9 |
| [byteid48](byteid48-summary.md) | id-refs | 1.007× | 0.956× | -2.62 | 1.00× | 1.68× | 0/0/0 | 16.3 |
| [byteid48](byteid48-summary.md) | id-full | 1.028× | 0.892× | -15.37 | 0.96× | 1.59× | 0/0/0 | 16.3 |
| [claim48](claim48-summary.md) | claim-base | 1.013× | 1.072× | +13.94 | 1.03× | 1.70× | 0/0/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.901× | 1.053× | -9.09 | 0.98× | 1.59× | 0/0/0 | 19.5 |
| [marker48](marker48-summary.md) | exact-slim | 0.975× | 0.917× | -16.42 | 0.95× | 1.61× | 1/1/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-sign | 0.942× | 1.020× | -12.86 | 0.97× | 1.66× | 1/1/1 | 17.7 |
| [marker48](marker48-summary.md) | exact-dense | 0.981× | 0.953× | -11.67 | 0.96× | 1.61× | 1/1/0 | 17.7 |
| [noise48](noise48-summary.md) | control-copy | 0.977× | 1.037× | +2.99 | 1.01× | 1.61× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 1.071× | 1.053× | +22.88 | 1.06× | 1.69× | 0/0/0 | 21.7 |
| [head48](head48-summary.md) | rank-head | 1.036× | 1.045× | +15.28 | 1.03× | 1.58× | 0/0/0 | 72.5 |
| [offsets48](offsets48-summary.md) | stream-direct | 1.008× | 1.054× | +11.95 | 1.03× | 1.68× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 0.964× | 1.039× | +9.54 | 1.02× | 1.65× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 1.141× | 0.997× | +35.46 | 1.10× | 1.75× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 0.972× | 0.979× | -10.06 | 0.96× | 1.65× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 1.043× | 1.088× | +17.44 | 1.06× | 1.71× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 0.992× | 1.085× | +15.03 | 1.07× | 1.67× | 0/0/0 | 19.3 |
| [publish48](publish48-summary.md) | publish-first | 0.993× | 1.076× | +3.09 | 1.00× | 1.61× | 1/1/0 | 17.3 |
| [publish48](publish48-summary.md) | exact-dense | 0.985× | 1.023× | -4.46 | 0.98× | 1.61× | 1/1/1 | 17.3 |
| [publish48](publish48-summary.md) | publish-dense | 0.981× | 1.021× | -0.15 | 1.01× | 1.56× | 1/1/0 | 17.3 |
| [counter48](counter48-summary.md) | counter-wide | 0.906× | 0.982× | -24.98 | 0.93× | 1.37× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 1.012× | 1.003× | +5.73 | 1.00× | 1.63× | 0/0/1 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 0.987× | 1.053× | -2.19 | 1.00× | 1.54× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.031× | 0.973× | +8.96 | 1.02× | 1.56× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.095× | 1.021× | +15.29 | 1.06× | 1.62× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.123× | 1.060× | +27.69 | 1.08× | 1.65× | 0/0/0 | 27.6 |
| [presence48](presence48-summary.md) | exact-sign | 0.997× | 0.973× | -8.84 | 0.97× | 1.55× | 1/0/4 | 38.6 |
| [presence48](presence48-summary.md) | publish-sign | 1.047× | 0.983× | +11.64 | 1.01× | 1.61× | 1/0/1 | 38.6 |
| [presence48](presence48-summary.md) | publish-dense | 1.028× | 0.943× | -3.03 | 0.99× | 1.63× | 1/0/3 | 38.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.056× | 0.964× | +12.38 | 1.03× | 1.72× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.034× | 1.067× | +15.07 | 1.05× | 1.73× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.100× | 0.988× | +12.32 | 1.02× | 1.65× | 0/0/0 | 21.6 |
| [share48](share48-summary.md) | share-one | 1.030× | 1.099× | +15.41 | 1.03× | 1.64× | 0/0/0 | 24.4 |
| [share48](share48-summary.md) | share-groups | 1.036× | 1.001× | +7.54 | 1.02× | 1.74× | 0/0/0 | 24.4 |
| [share48](share48-summary.md) | share-soon | 1.019× | 0.970× | +1.00 | 0.99× | 1.55× | 0/0/0 | 24.4 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.015× | 1.035× | +12.12 | 1.04× | 1.69× | 1/1/3 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 0.989× | 0.987× | -5.22 | 0.98× | 1.63× | 1/1/1 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.049× | 1.130× | +35.01 | 1.12× | 1.79× | 1/1/1 | 25.2 |
| [manyhelper48](manyhelper48-summary.md) | direct-index-next | 1.069× | 1.028× | +12.47 | 1.04× | 1.62× | 6/0/2 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-lend | 1.108× | 1.008× | +14.07 | 1.04× | 1.66× | 6/0/5 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-pages | 0.972× | 1.038× | +0.92 | 1.01× | 1.63× | 6/0/2 | 25.3 |

## Q21 URL contains

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 1.019× | 1.050× | +14.66 | 1.05× | 3.26× | 0/2/1 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.242× | 0.954× | +18.79 | 1.05× | 3.69× | 0/2/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 0.982× | 1.008× | -1.09 | 1.00× | 3.34× | 0/1/2 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.987× | 0.979× | -4.63 | 0.98× | 3.43× | 0/1/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.040× | 1.011× | +9.21 | 1.02× | 3.41× | 0/1/1 | 27.6 |

## Q11 distinct users by model

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [active48](active48-summary.md) | active-cache | 1.015× | 0.984× | +0.87 | 1.01× | 2.54× | 0/2/0 | 16.2 |
| [active48](active48-summary.md) | active-span | 0.968× | 1.008× | -1.73 | 1.00× | 2.47× | 0/2/0 | 16.2 |
| [span48](span48-summary.md) | pair-raw | 1.024× | 1.009× | +0.46 | 1.03× | 2.66× | 0/0/0 | 25.6 |
| [span48](span48-summary.md) | pair-span | 1.047× | 1.038× | +1.91 | 1.00× | 2.49× | 0/0/0 | 25.6 |
| [stream48](stream48-summary.md) | stream-direct | 0.980× | 0.914× | -4.93 | 0.95× | 2.28× | 0/3/0 | 50.4 |
| [stream48](stream48-summary.md) | stream-runs | 1.002× | 0.907× | -2.42 | 0.95× | 2.43× | 0/3/0 | 50.4 |
| [index48](index48-summary.md) | reduce-index | 1.006× | 1.001× | +0.28 | 0.99× | 2.45× | 0/2/0 | 515.0 |
| [index48](index48-summary.md) | reduce-offset | 1.021× | 1.032× | +1.14 | 1.01× | 2.68× | 0/2/0 | 515.0 |
| [first48](first48-summary.md) | first-measure | 1.019× | 0.984× | -0.53 | 0.99× | 2.33× | 0/0/0 | 13.7 |
| [first48](first48-summary.md) | first-check | 1.022× | 0.976× | -0.30 | 0.98× | 2.28× | 0/0/0 | 13.7 |
| [carry48](carry48-summary.md) | carry-hash | 0.965× | 0.994× | -0.48 | 0.99× | 2.27× | 0/0/0 | 26.1 |
| [carry48](carry48-summary.md) | carry-plain | 1.008× | 1.001× | +0.12 | 1.00× | 2.37× | 0/0/0 | 26.1 |
| [late48](late48-summary.md) | first-measure | 0.981× | 1.010× | -0.76 | 0.97× | 2.24× | 0/2/0 | 29.1 |
| [late48](late48-summary.md) | first-late | 0.992× | 0.999× | -0.15 | 0.99× | 2.26× | 0/2/0 | 29.1 |
| [late48](late48-summary.md) | first-guide | 0.991× | 0.998× | -0.29 | 0.98× | 2.27× | 0/2/0 | 29.1 |
| [offset48](offset48-summary.md) | offset-four | 1.002× | 1.077× | +1.23 | 1.01× | 2.44× | 0/2/0 | 17.9 |
| [offset48](offset48-summary.md) | offset-eight | 0.994× | 1.071× | +0.25 | 0.98× | 2.30× | 0/2/0 | 17.9 |
| [byteid48](byteid48-summary.md) | id-refs | 1.190× | 1.159× | +7.08 | 1.17× | 2.84× | 0/0/0 | 16.3 |
| [byteid48](byteid48-summary.md) | id-full | 1.132× | 1.129× | +5.83 | 1.14× | 2.77× | 0/0/0 | 16.3 |
| [claim48](claim48-summary.md) | claim-base | 0.977× | 0.992× | -0.87 | 0.99× | 2.49× | 0/1/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.977× | 0.950× | -1.81 | 0.98× | 2.49× | 0/1/0 | 19.5 |
| [cycle48](cycle48-summary.md) | active-cache | 0.961× | 1.019× | -0.61 | 1.01× | 2.33× | 0/0/0 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-page | 0.974× | 1.027× | +0.23 | 1.00× | 2.36× | 0/0/0 | 65.8 |
| [cycle48](cycle48-summary.md) | cycle-probe | 0.970× | 1.008× | -0.11 | 1.00× | 2.39× | 0/0/0 | 65.8 |
| [noise48](noise48-summary.md) | control-copy | 1.007× | 1.008× | +0.37 | 1.00× | 2.36× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 0.997× | 1.001× | +0.03 | 1.00× | 2.37× | 0/0/0 | 21.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-index | 1.037× | 1.081× | +1.81 | 1.05× | 2.51× | 1/1/0 | 26.7 |
| [repeatindex48](repeatindex48-summary.md) | reduce-offset | 0.943× | 1.020× | -2.42 | 0.96× | 2.51× | 1/1/0 | 26.7 |
| [stamp48](stamp48-summary.md) | reduce-index | 1.008× | 1.026× | +0.82 | 1.01× | 2.29× | 0/1/0 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-index | 1.008× | 0.987× | +0.00 | 1.00× | 2.27× | 0/1/0 | 33.6 |
| [stamp48](stamp48-summary.md) | stamp-clear | 0.969× | 1.003× | +0.09 | 1.00× | 2.22× | 0/1/0 | 33.6 |
| [offsets48](offsets48-summary.md) | stream-direct | 0.894× | 1.032× | -1.36 | 0.96× | 2.34× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 0.970× | 1.004× | -0.36 | 0.99× | 2.33× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 0.965× | 1.015× | -0.99 | 0.99× | 2.48× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 1.010× | 0.994× | +0.33 | 1.00× | 2.38× | 0/1/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 0.995× | 1.013× | +0.38 | 1.00× | 2.38× | 0/1/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.012× | 0.984× | +0.18 | 1.01× | 2.43× | 0/1/0 | 19.3 |
| [counter48](counter48-summary.md) | counter-wide | 1.001× | 0.997× | +0.04 | 1.04× | 2.40× | 0/1/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 0.993× | 0.994× | -0.35 | 1.01× | 2.43× | 0/1/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 0.958× | 0.984× | -1.87 | 0.96× | 2.37× | 0/1/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.023× | 1.005× | +0.71 | 1.01× | 2.33× | 0/1/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.035× | 1.027× | +1.51 | 1.02× | 2.42× | 0/1/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.024× | 1.014× | +0.92 | 1.01× | 2.39× | 0/1/0 | 27.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.005× | 1.042× | +1.02 | 1.01× | 2.33× | 0/1/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.000× | 1.008× | +0.56 | 1.01× | 2.31× | 0/1/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.025× | 1.060× | +1.80 | 1.03× | 2.37× | 0/1/0 | 21.6 |
| [append48](append48-summary.md) | append-fall | 0.997× | 0.987× | -0.23 | 0.99× | 2.25× | 0/1/0 | 23.0 |
| [append48](append48-summary.md) | append-stream | 0.997× | 0.999× | -0.17 | 1.01× | 2.28× | 0/1/0 | 23.0 |
| [append48](append48-summary.md) | append-ahead | 1.009× | 0.983× | -0.20 | 1.00× | 2.29× | 0/1/0 | 23.0 |
| [share48](share48-summary.md) | share-one | 0.970× | 1.056× | +0.31 | 1.01× | 2.38× | 0/2/0 | 24.4 |
| [share48](share48-summary.md) | share-groups | 0.997× | 0.993× | -0.13 | 1.00× | 2.36× | 0/2/0 | 24.4 |
| [share48](share48-summary.md) | share-soon | 0.989× | 0.989× | -0.61 | 0.99× | 2.31× | 0/2/0 | 24.4 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 0.957× | 0.992× | -1.27 | 1.00× | 2.46× | 0/1/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 0.989× | 1.002× | -0.04 | 1.01× | 2.48× | 0/1/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.034× | 1.023× | +1.33 | 1.02× | 2.43× | 0/1/0 | 25.2 |

## Q5 distinct users

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 1.000× | 0.946× | -2.90 | 0.98× | 2.76× | 1/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.992× | 1.030× | +1.57 | 1.04× | 3.01× | 1/0/1 | 30.4 |
| [marker48](marker48-summary.md) | exact-slim | 1.041× | 1.030× | +4.15 | 1.04× | 2.93× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-sign | 1.002× | 1.024× | +1.71 | 1.02× | 2.89× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-dense | 0.983× | 1.043× | +2.60 | 1.02× | 2.93× | 0/0/0 | 17.7 |
| [publish48](publish48-summary.md) | publish-first | 1.012× | 1.019× | +1.84 | 1.01× | 3.00× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | exact-dense | 0.998× | 0.990× | -0.65 | 0.99× | 2.92× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | publish-dense | 1.003× | 1.049× | +2.11 | 1.01× | 3.02× | 0/0/0 | 17.3 |
| [quiet48](quiet48-summary.md) | control-copy | 0.946× | 1.047× | -0.89 | 0.99× | 2.95× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.964× | 1.036× | -0.96 | 0.99× | 2.92× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.972× | 0.971× | -2.95 | 0.97× | 2.83× | 0/0/0 | 27.6 |
| [presence48](presence48-summary.md) | exact-sign | 0.985× | 1.009× | -0.49 | 0.99× | 2.91× | 0/0/0 | 38.6 |
| [presence48](presence48-summary.md) | publish-sign | 0.984× | 0.998× | -0.89 | 1.00× | 2.97× | 0/0/0 | 38.6 |
| [presence48](presence48-summary.md) | publish-dense | 1.010× | 1.010× | +1.00 | 1.01× | 2.95× | 0/0/0 | 38.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.009× | 0.943× | -1.63 | 1.00× | 2.83× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.016× | 0.931× | -4.12 | 0.97× | 2.75× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.114× | 1.019× | +3.57 | 1.03× | 3.02× | 0/0/0 | 21.6 |
| [lend48](lend48-summary.md) | lend-one | 1.005× | 0.977× | -1.97 | 0.98× | 2.97× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-pages | 0.997× | 0.957× | -1.19 | 0.99× | 2.93× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-soon | 0.979× | 0.969× | -3.37 | 0.98× | 2.95× | 0/0/0 | 46.7 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 0.954× | 0.982× | -2.44 | 0.98× | 2.83× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 0.937× | 1.016× | -3.57 | 0.96× | 2.74× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 0.990× | 1.001× | -0.19 | 0.99× | 2.86× | 0/0/0 | 25.2 |
| [manyhelper48](manyhelper48-summary.md) | direct-index-next | 0.979× | 1.002× | -1.56 | 0.99× | 2.94× | 0/0/0 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-lend | 0.970× | 1.025× | +0.02 | 1.00× | 2.98× | 0/0/0 | 25.3 |
| [manyhelper48](manyhelper48-summary.md) | direct-pages | 0.968× | 0.944× | -3.59 | 0.98× | 3.02× | 0/0/0 | 25.3 |

## SF10 lineitem

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 0.959× | 1.017× | -0.95 | 1.01× | 2.71× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.067× | 1.058× | +2.79 | 1.06× | 2.76× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 0.989× | 1.005× | -0.14 | 1.00× | 2.67× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.994× | 0.997× | -0.24 | 0.99× | 2.68× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.990× | 1.001× | +0.02 | 1.00× | 2.66× | 0/0/0 | 27.6 |

## Q37 URL ranking

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 0.990× | 0.996× | -0.10 | 1.00× | 2.01× | 0/0/0 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 1.004× | 1.018× | +0.40 | 1.04× | 2.11× | 0/0/0 | 19.1 |
| [bank48](bank48-summary.md) | bank-four | 1.070× | 0.965× | +0.26 | 1.00× | 2.06× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 1.024× | 1.000× | +0.19 | 1.01× | 2.11× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 1.029× | 0.986× | +0.20 | 1.01× | 2.06× | 0/0/0 | 134.3 |
| [read48](read48-summary.md) | read-next | 1.015× | 1.035× | +0.78 | 1.02× | 2.11× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.968× | 0.964× | -1.08 | 1.02× | 2.06× | 0/0/0 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.826× | 0.844× | -5.24 | 0.83× | 1.78× | 0/0/0 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 0.966× | 0.963× | -1.00 | 0.97× | 2.01× | 0/0/0 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 1.045× | 0.995× | +0.48 | 1.02× | 2.14× | 0/0/0 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.003× | 0.971× | -0.44 | 1.00× | 2.04× | 0/0/0 | 39.5 |
| [first48](first48-summary.md) | first-measure | 1.009× | 0.985× | +0.00 | 0.98× | 2.19× | 0/0/0 | 13.7 |
| [first48](first48-summary.md) | first-check | 0.986× | 0.966× | -0.71 | 0.99× | 2.24× | 0/0/0 | 13.7 |
| [late48](late48-summary.md) | first-measure | 0.981× | 1.013× | +0.01 | 1.00× | 2.12× | 0/0/0 | 29.1 |
| [late48](late48-summary.md) | first-late | 0.986× | 1.011× | -0.12 | 1.00× | 2.12× | 0/0/0 | 29.1 |
| [late48](late48-summary.md) | first-guide | 0.993× | 1.009× | +0.12 | 1.00× | 2.12× | 0/0/0 | 29.1 |
| [byteid48](byteid48-summary.md) | id-refs | 1.059× | 1.022× | +1.04 | 1.06× | 2.06× | 0/0/0 | 16.3 |
| [byteid48](byteid48-summary.md) | id-full | 1.039× | 1.035× | +0.96 | 1.04× | 2.08× | 0/0/0 | 16.3 |
| [claim48](claim48-summary.md) | claim-base | 1.036× | 1.012× | +0.74 | 1.01× | 2.09× | 0/0/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 1.029× | 1.014× | +0.57 | 0.99× | 2.09× | 0/0/0 | 19.5 |
| [marker48](marker48-summary.md) | exact-slim | 0.992× | 1.012× | +0.16 | 1.00× | 2.17× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-sign | 0.991× | 1.016× | +0.11 | 1.00× | 2.21× | 0/0/0 | 17.7 |
| [marker48](marker48-summary.md) | exact-dense | 0.960× | 0.987× | -0.74 | 0.98× | 2.15× | 0/0/0 | 17.7 |
| [noise48](noise48-summary.md) | control-copy | 1.006× | 1.011× | +0.28 | 1.01× | 2.13× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 0.992× | 0.989× | -0.27 | 1.00× | 2.10× | 0/0/0 | 21.7 |
| [head48](head48-summary.md) | rank-head | 0.987× | 1.030× | +0.36 | 1.03× | 2.01× | 0/0/0 | 72.5 |
| [offsets48](offsets48-summary.md) | stream-direct | 0.991× | 1.013× | +0.05 | 1.00× | 2.12× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 1.010× | 1.013× | +0.32 | 1.01× | 2.15× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 0.987× | 0.993× | -0.29 | 0.99× | 2.10× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 1.007× | 0.994× | +0.03 | 1.02× | 2.12× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 1.008× | 0.993× | -0.01 | 1.01× | 2.10× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 1.002× | 1.001× | +0.02 | 1.00× | 2.11× | 0/0/0 | 19.3 |
| [publish48](publish48-summary.md) | publish-first | 0.995× | 1.005× | +0.08 | 1.02× | 2.11× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | exact-dense | 1.003× | 0.981× | -0.20 | 1.00× | 2.04× | 0/0/0 | 17.3 |
| [publish48](publish48-summary.md) | publish-dense | 1.011× | 1.013× | +0.34 | 1.02× | 2.07× | 0/0/0 | 17.3 |
| [neighbor48](neighbor48-summary.md) | neighbor-set | 1.018× | 1.002× | +0.37 | 0.99× | 2.11× | 0/0/0 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-wide | 1.041× | 1.042× | +1.27 | 1.04× | 2.19× | 0/0/0 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-all | 1.033× | 1.014× | +0.67 | 0.99× | 2.10× | 0/0/0 | 36.1 |
| [counter48](counter48-summary.md) | counter-wide | 1.015× | 1.033× | +0.69 | 1.03× | 2.11× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 0.967× | 1.044× | +0.06 | 0.99× | 2.14× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 1.018× | 0.987× | -0.12 | 0.98× | 2.12× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 0.997× | 0.981× | -0.35 | 0.99× | 2.07× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.995× | 1.000× | -0.12 | 1.01× | 2.11× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.008× | 0.987× | -0.03 | 1.00× | 2.11× | 0/0/0 | 27.6 |
| [presence48](presence48-summary.md) | exact-sign | 0.984× | 1.003× | +0.03 | 0.98× | 2.15× | 0/0/0 | 38.6 |
| [presence48](presence48-summary.md) | publish-sign | 0.990× | 0.972× | -0.59 | 0.98× | 2.12× | 0/0/0 | 38.6 |
| [presence48](presence48-summary.md) | publish-dense | 1.013× | 0.977× | -0.30 | 0.96× | 2.14× | 0/0/0 | 38.6 |
| [fused48](fused48-summary.md) | direct-index-next | 1.017× | 1.000× | +0.28 | 1.01× | 2.09× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.000× | 0.995× | -0.14 | 1.00× | 2.03× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 0.996× | 1.006× | +0.01 | 1.00× | 2.06× | 0/0/0 | 21.6 |
| [lend48](lend48-summary.md) | lend-one | 0.962× | 1.027× | +0.16 | 1.02× | 2.12× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-pages | 1.003× | 0.987× | -0.04 | 1.00× | 2.14× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-soon | 0.979× | 0.994× | -0.42 | 1.00× | 2.12× | 0/0/0 | 46.7 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 1.015× | 1.018× | +0.40 | 1.02× | 2.09× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 1.000× | 0.974× | -0.16 | 1.01× | 2.02× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.008× | 1.040× | +0.33 | 1.01× | 2.08× | 0/0/0 | 25.2 |

## Q38 Title ranking

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [strings47](strings47-summary.md) | page-compared | 0.976× | 1.016× | -0.09 | 1.00× | 2.62× | 0/0/0 | 19.1 |
| [strings47](strings47-summary.md) | compare-lines | 1.004× | 1.009× | +0.09 | 0.99× | 2.63× | 0/0/0 | 19.1 |
| [bank48](bank48-summary.md) | bank-four | 0.985× | 1.019× | +0.01 | 1.01× | 2.65× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-peek | 0.996× | 0.989× | -0.10 | 1.00× | 2.59× | 0/0/0 | 134.3 |
| [bank48](bank48-summary.md) | bank-fold | 1.017× | 1.001× | +0.15 | 1.00× | 2.64× | 0/0/0 | 134.3 |
| [read48](read48-summary.md) | read-next | 1.016× | 1.011× | +0.21 | 0.99× | 2.65× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 0.969× | 0.970× | -0.43 | 1.00× | 2.52× | 0/0/0 | 30.4 |
| [starts48](starts48-summary.md) | start-one | 0.978× | 0.930× | -0.50 | 0.99× | 2.40× | 0/0/0 | 38.1 |
| [starts48](starts48-summary.md) | start-two | 1.025× | 1.003× | +0.22 | 1.02× | 2.49× | 0/0/0 | 38.1 |
| [ahead48](ahead48-summary.md) | ahead-next | 1.035× | 1.052× | +0.54 | 1.03× | 2.79× | 0/0/0 | 39.5 |
| [ahead48](ahead48-summary.md) | ahead-two | 1.018× | 1.026× | +0.24 | 1.02× | 2.79× | 0/0/0 | 39.5 |
| [claim48](claim48-summary.md) | claim-base | 0.987× | 1.020× | +0.00 | 1.00× | 2.64× | 0/0/0 | 19.5 |
| [claim48](claim48-summary.md) | claim-both | 0.978× | 1.013× | -0.11 | 1.00× | 2.60× | 0/0/0 | 19.5 |
| [noise48](noise48-summary.md) | control-copy | 0.987× | 0.971× | -0.23 | 0.98× | 2.57× | 0/0/0 | 21.7 |
| [noise48](noise48-summary.md) | stream-direct | 1.006× | 0.986× | -0.13 | 0.99× | 2.64× | 0/0/0 | 21.7 |
| [head48](head48-summary.md) | rank-head | 0.960× | 1.014× | -0.02 | 1.02× | 2.42× | 0/0/0 | 72.5 |
| [offsets48](offsets48-summary.md) | stream-direct | 0.988× | 1.008× | +0.04 | 1.01× | 2.63× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | ahead-next | 1.017× | 1.004× | +0.07 | 1.00× | 2.63× | 0/0/0 | 37.4 |
| [offsets48](offsets48-summary.md) | direct-next | 1.029× | 0.977× | +0.19 | 1.00× | 2.62× | 0/0/0 | 37.4 |
| [combined48](combined48-summary.md) | stream-direct | 1.003× | 1.004× | +0.05 | 1.00× | 2.66× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index | 0.949× | 0.996× | -0.26 | 0.97× | 2.52× | 0/0/0 | 19.3 |
| [combined48](combined48-summary.md) | direct-index-next | 0.995× | 1.021× | +0.02 | 0.99× | 2.63× | 0/0/0 | 19.3 |
| [neighbor48](neighbor48-summary.md) | neighbor-set | 1.000× | 0.995× | -0.00 | 0.99× | 2.67× | 0/0/0 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-wide | 0.988× | 0.965× | -0.35 | 0.99× | 2.64× | 0/0/0 | 36.1 |
| [neighbor48](neighbor48-summary.md) | neighbor-all | 0.976× | 0.974× | -0.38 | 0.98× | 2.62× | 0/0/0 | 36.1 |
| [counter48](counter48-summary.md) | counter-wide | 1.014× | 1.001× | +0.18 | 1.02× | 2.62× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-half | 1.019× | 0.955× | -0.17 | 0.98× | 2.65× | 0/0/0 | 124.9 |
| [counter48](counter48-summary.md) | counter-two | 1.019× | 1.009× | +0.13 | 1.01× | 2.70× | 0/0/0 | 124.9 |
| [quiet48](quiet48-summary.md) | control-copy | 1.025× | 1.004× | +0.23 | 1.01× | 2.75× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.997× | 0.962× | -0.15 | 1.00× | 2.68× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.987× | 1.004× | -0.07 | 0.99× | 2.75× | 0/0/0 | 27.6 |
| [fused48](fused48-summary.md) | direct-index-next | 0.985× | 1.013× | -0.14 | 0.99× | 2.56× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-sign | 1.017× | 1.022× | +0.27 | 1.00× | 2.62× | 0/0/0 | 21.6 |
| [fused48](fused48-summary.md) | fused-once | 1.005× | 1.012× | +0.15 | 1.00× | 2.61× | 0/0/0 | 21.6 |
| [lend48](lend48-summary.md) | lend-one | 1.052× | 0.987× | +0.43 | 1.00× | 2.73× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-pages | 1.034× | 0.993× | +0.14 | 1.00× | 2.71× | 0/0/0 | 46.7 |
| [lend48](lend48-summary.md) | lend-soon | 0.985× | 0.993× | -0.21 | 1.01× | 2.60× | 0/0/0 | 46.7 |
| [blendhelper48](blendhelper48-summary.md) | direct-index-next | 0.997× | 0.982× | -0.13 | 0.99× | 2.60× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | lend-fixed | 0.990× | 1.017× | +0.02 | 0.99× | 2.60× | 0/0/0 | 25.2 |
| [blendhelper48](blendhelper48-summary.md) | direct-lend | 1.028× | 0.991× | +0.16 | 1.01× | 2.61× | 0/0/0 | 25.2 |

## NYC taxi

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 1.076× | 1.062× | +0.80 | 1.06× | 2.87× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.126× | 0.962× | +0.37 | 1.01× | 2.69× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 1.009× | 0.993× | +0.01 | 1.00× | 2.88× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.007× | 1.003× | +0.07 | 1.00× | 2.85× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.000× | 0.993× | -0.01 | 0.99× | 2.87× | 0/0/0 | 27.6 |

## Hits regions

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [quiet48](quiet48-summary.md) | control-copy | 1.055× | 1.043× | +0.27 | 1.00× | 2.09× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.025× | 1.020× | +0.10 | 1.01× | 2.05× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.043× | 0.997× | +0.12 | 1.00× | 2.09× | 0/0/0 | 27.6 |

## Q2 count

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 1.056× | 0.943× | -0.15 | 0.95× | 7.43× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.029× | 1.032× | +0.10 | 1.01× | 7.30× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 1.047× | 0.989× | +0.01 | 1.01× | 7.69× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.040× | 1.006× | +0.04 | 1.01× | 7.79× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.057× | 1.002× | +0.07 | 1.02× | 7.71× | 0/0/0 | 27.6 |

## Q8 grouped count

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 1.006× | 1.002× | +0.00 | 0.99× | 9.46× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.013× | 1.008× | +0.03 | 0.97× | 9.23× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 0.991× | 0.991× | -0.03 | 1.00× | 9.21× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.999× | 1.009× | +0.02 | 1.00× | 9.26× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.995× | 1.045× | +0.06 | 1.02× | 9.40× | 0/0/0 | 27.6 |

## URL nonempty

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 0.999× | 1.014× | +0.12 | 1.00× | 4.60× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.007× | 1.013× | +0.10 | 0.90× | 4.82× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 1.001× | 1.002× | +0.02 | 0.98× | 4.78× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 0.989× | 1.002× | -0.02 | 1.01× | 4.82× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.997× | 1.010× | +0.01 | 1.00× | 4.82× | 0/0/0 | 27.6 |

## Title nonempty

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [read48](read48-summary.md) | read-next | 0.990× | 0.987× | -0.50 | 0.98× | 2.11× | 0/0/0 | 30.4 |
| [read48](read48-summary.md) | read-ready | 1.019× | 0.998× | +0.08 | 0.98× | 2.13× | 0/0/0 | 30.4 |
| [quiet48](quiet48-summary.md) | control-copy | 1.005× | 1.013× | +0.29 | 0.99× | 2.14× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.007× | 0.993× | -0.01 | 1.00× | 2.14× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 1.010× | 0.971× | -0.06 | 1.00× | 2.14× | 0/0/0 | 27.6 |

## Model nonempty

| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [quiet48](quiet48-summary.md) | control-copy | 0.991× | 0.990× | -0.01 | 1.00× | 4.43× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-quiet | 1.013× | 0.988× | -0.00 | 0.98× | 4.40× | 0/0/0 | 27.6 |
| [quiet48](quiet48-summary.md) | direct-index-next | 0.987× | 0.992× | -0.01 | 0.99× | 4.34× | 0/0/0 | 27.6 |
