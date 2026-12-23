# Idle workers on complete passes

Each pass includes v47, the combined reader and DuckDB. The combined reader also includes direct offsets, compact reducer indexes and an extra prefetch. The comparisons here measure their joint effect. See the separate four-reader comparison to isolate the workers.

The grouping uses [separate instrumented runs](lend48-work.md) of the same files-first schedule and helper limit on the v47 base. Had help means at least one such run acquired a page. No help seen contains the other scalar string DISTINCT cases. Which workers actually ran can vary. There are no counters in the timed reader.

Add times within each pass before comparing. A and B are median speedups over v47 in the two orders. Faster counts strict wins over v47. CPU uses guest-wide time and can include other activity. Savings are paired median milliseconds against v47. At 2× counts passes taking at most half DuckDB’s time. A positive median gap is the time in milliseconds still to save. Reads counts calls with positive guest read volume for v47, trial and DuckDB.

## Other 14 · direct-lend

- Distinct original URLs had helpers in 4/4 instrumented calls. Their median share of newly observed keys was 3.69%.
- Distinct titles had helpers in 4/4 instrumented calls. Their median share of newly observed keys was 1.93%.
- Distinct campaigns had helpers in 0/4 instrumented calls. Their median share of newly observed keys was 0.00%.

### [alternate-lend48](alternate-lend48.md)

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 0.935× | 1.154× | 1.022× | 13/24 | 0.991× | +11.12 | 1.682× | 1.711× | 4/24 | +79.90 | 0 / 0 / 3 |
| Had help | 2 | 0.871× | 1.334× | 1.088× | 14/24 | 1.010× | +12.79 | 1.348× | 1.437× | 2/24 | +42.33 | 0 / 0 / 0 |
| No help seen | 1 | 0.920× | 0.985× | 0.927× | 9/24 | 0.956× | -0.14 | 3.724× | 3.640× | 24/24 | -1.54 | 0 / 0 / 0 |
| Other operations | 11 | 0.982× | 1.091× | 1.054× | 13/24 | 1.038× | +21.67 | 1.765× | 1.891× | 6/24 | +22.24 | 0 / 0 / 3 |

### [alternate-lent48](alternate-lent48.md)

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 1.047× | 1.001× | 1.001× | 12/24 | 0.965× | -0.85 | 1.835× | 1.854× | 8/24 | +55.49 | 0 / 0 / 5 |
| Had help | 2 | 0.834× | 1.084× | 1.037× | 13/24 | 0.941× | +7.96 | 1.237× | 1.374× | 6/24 | +55.68 | 0 / 0 / 0 |
| No help seen | 1 | 0.985× | 0.962× | 0.980× | 10/24 | 0.991× | -0.05 | 3.808× | 3.828× | 24/24 | -2.07 | 0 / 0 / 0 |
| Other operations | 11 | 1.107× | 0.948× | 1.035× | 13/24 | 1.012× | +14.72 | 1.860× | 2.044× | 13/24 | -9.37 | 0 / 0 / 5 |

### Pooled · 48 passes

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 14 | 0.944× | 1.090× | 1.022× | 25/48 | 0.991× | +11.12 | 1.718× | 1.754× | 12/48 | +70.96 | 0 / 0 / 8 |
| Had help | 2 | 0.851× | 1.223× | 1.058× | 27/48 | 0.963× | +9.12 | 1.302× | 1.415× | 8/48 | +48.00 | 0 / 0 / 0 |
| No help seen | 1 | 0.931× | 0.981× | 0.955× | 19/48 | 0.961× | -0.09 | 3.724× | 3.690× | 48/48 | -1.81 | 0 / 0 / 0 |
| Other operations | 11 | 0.998× | 1.074× | 1.047× | 26/48 | 1.038× | +18.99 | 1.800× | 1.910× | 19/48 | +18.38 | 0 / 0 / 8 |

## Expanded 18 · direct-lend

- Q6 distinct phrases had helpers in 2/4 instrumented calls. Their median share of newly observed keys was 0.06%.

### [main-lend48](main-lend48.md)

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.294× | 1.008× | 1.127× | 13/24 | 1.090× | +559.27 | 2.040× | 2.210× | 14/24 | -399.20 | 338 / 348 / 357 |
| Had help | 1 | 0.651× | 1.127× | 1.071× | 15/24 | 1.091× | +17.83 | 1.769× | 1.569× | 5/24 | +69.03 | 17 / 16 / 7 |
| Other operations | 17 | 1.385× | 0.932× | 1.061× | 12/24 | 1.111× | +131.71 | 2.085× | 2.223× | 14/24 | -435.06 | 321 / 332 / 350 |

### [main-lent48](main-lent48.md)

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.189× | 0.921× | 1.025× | 12/24 | 1.034× | +142.69 | 2.288× | 2.674× | 17/24 | -2184.85 | 332 / 334 / 374 |
| Had help | 1 | 0.950× | 1.050× | 1.008× | 12/24 | 0.986× | +3.49 | 1.865× | 1.848× | 9/24 | +28.49 | 15 / 13 / 12 |
| Other operations | 17 | 1.235× | 0.920× | 1.004× | 12/24 | 1.019× | +7.12 | 2.312× | 2.652× | 17/24 | -1945.46 | 317 / 321 / 362 |

### Pooled · 48 passes

| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| All | 18 | 1.189× | 0.929× | 1.068× | 25/48 | 1.053× | +349.60 | 2.114× | 2.398× | 31/48 | -809.31 | 670 / 682 / 731 |
| Had help | 1 | 0.797× | 1.127× | 1.045× | 27/48 | 1.050× | +14.32 | 1.820× | 1.643× | 14/48 | +55.63 | 32 / 29 / 19 |
| Other operations | 17 | 1.235× | 0.926× | 1.004× | 24/48 | 1.038× | +7.12 | 2.246× | 2.426× | 31/48 | -1093.42 | 638 / 653 / 712 |

