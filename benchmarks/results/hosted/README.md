# Native Linux ARM64 comparisons

[Method and rerun instructions](../../hosted/README.md) · [Machine-readable history](history.json) · [Raw recordings](recordings/)

Each section is one complete run on its own VM. Hardware and image versions can change between runs. Keep the Apple guest results separate.

## 2027-01-02T000107Z · Neoverse-V3

[Run 53219474463, attempt 1](https://github.com/kamikaz1k/zeroduck/actions/runs/53219474463/attempts/1) · [Source 0ea06444](https://github.com/kamikaz1k/zeroduck/tree/0ea06444dfa4dcc758430be547cc252d643dbd63) · GitHub ubuntu-24.04-arm, image 20261213.212.1, four CPUs, 5 GiB, swap off. DuckDB v2.0.1 (Cyanoptera) 8d78114e90, iceblood 0.5.0 (02296404). 6,588 verified results on 201 local inputs (15.39 GiB).

| Bytes or median ms | ZeroDuck | DuckDB | Iceblood | ./zeroduck |
|---|---:|---:|---:|---:|
| ELF bytes | 74204 | 75508568 | 32242944 | same ZeroDuck ELF |
| Cold to first open | 0.598 | 75.664 | 39.634 | 6.638 |
| Cold to process exit | 1.433 | 85.619 | 58.124 | 7.571 |
| Cached to first open | 0.216 | 21.639 | 2.632 | 5.680 |
| Cached to process exit | 0.890 | 27.511 | 4.404 | 6.468 |

| Sum of per-query medians (seconds) | ZeroDuck | DuckDB | Iceblood | ./zeroduck |
|---|---:|---:|---:|---:|
| Public command control · 4 CPU · 18 single-table queries | 3.941 | 8.220 | 3.550 | 6.099 |
| Public command control · 4 CPU · 18 aggregate joins | 0.999 | 2.933 | 1.343 | 1.564 |
| New process · 4 CPU · 18 single-table queries | 3.822 | 8.038 | 3.559 | — |
| New process · 4 CPU · 18 aggregate joins | 0.982 | 2.886 | 1.327 | — |
| New process · 1 CPU · 18 single-table queries | 13.539 | 29.038 | 13.349 | — |
| New process · 1 CPU · 18 aggregate joins | 3.711 | 9.218 | 4.888 | — |
| Session #1 · 4 CPU · 18 single-table queries | 3.540 | 7.731 | 3.475 | — |
| Session #1 · 4 CPU · 18 aggregate joins | 1.003 | 2.751 | 1.267 | — |
| Session #2 · 4 CPU · 18 single-table queries | 3.932 | 6.995 | 3.357 | — |
| Session #2 · 4 CPU · 18 aggregate joins | 0.988 | 2.276 | 1.294 | — |
| Session #3 · 4 CPU · 18 single-table queries | 3.932 | 7.041 | 2.604 | — |
| Session #3 · 4 CPU · 18 aggregate joins | 0.987 | 2.268 | 0.770 | — |
| Session #4 · 4 CPU · 18 single-table queries | 3.928 | 7.032 | 2.599 | — |
| Session #4 · 4 CPU · 18 aggregate joins | 0.989 | 2.269 | 0.765 | — |
| Additional scans · 4 CPU · 14 additional scans | 1.029 | 2.224 | 1.147 | — |

Cold covers private executable, scripts where applicable and probe data in Linux’s page cache. Session requests share one connection per query, engine and round. Request 1 includes initialization still pending at submission. ZeroDuck’s prompt starts the reader each time. The separate command control uses absolute paths. A dash means the launcher was unmeasured.
