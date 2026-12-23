## Time in exact byte comparisons

Share of sampled instruction locations for v47, two vectors and four vectors in that order. Samples cover ten instrumented calls per reader, separate from the [paired timings](strings47-summary.md). Length checks include their load. Payload covers every byte-equality path. The last column narrows this to the long comparison loop, including its common tail. The columns overlap. A dash indicates no interrupt during these very short calls. Small percentages and short queries can vary substantially with sample placement.

| Input | Samples | Length, % | Payload, % | Long loop, % |
|---|---:|---:|---:|---:|
| equal-none-small-exact | 0 / 0 / 0 | — / — / — | — / — / — | — / — / — |
| equal-none-border-exact | 0 / 1 / 7 | — / 0.00 / 0.00 | — / 0.00 / 0.00 | — / 0.00 / 0.00 |
| equal-none-medium-exact | 44 / 0 / 0 | 0.00 / — / — | 0.00 / — / — | 0.00 / — / — |
| equal-none-longer-exact | 53 / 47 / 41 | 0.00 / 0.00 / 0.00 | 11.32 / 6.38 / 12.20 | 11.32 / 4.26 / 9.76 |
| equal-snappy-longer-group | 185 / 98 / 68 | 1.62 / 0.00 / 0.00 | 15.68 / 25.51 / 22.06 | 15.14 / 24.49 / 19.12 |
| equal-snappy-medium-group | 38 / 11 / 16 | 0.00 / 0.00 / 0.00 | 23.68 / 18.18 / 12.50 | 23.68 / 18.18 / 12.50 |
| exact-URL-8 | 1,791 / 1,564 / 1,582 | 0.28 / 0.90 / 0.44 | 7.15 / 6.20 / 6.64 | 6.42 / 5.56 / 5.69 |
| exact-Title-8 | 1,904 / 1,749 / 1,767 | 0.42 / 0.51 / 0.23 | 10.56 / 9.55 / 10.07 | 9.30 / 8.06 / 8.83 |
| exact-Referer-8 | 1,668 / 1,579 / 1,684 | 0.48 / 0.19 / 0.36 | 4.56 / 3.80 / 5.76 | 3.66 / 3.48 / 5.29 |
| phrases100 | 4,751 / 5,250 / 5,130 | 0.15 / 0.53 / 0.41 | 1.56 / 1.62 / 2.20 | 1.20 / 1.28 / 1.73 |
| top100 | 6,622 / 4,675 / 5,535 | 0.82 / 0.30 / 0.51 | 1.48 / 1.80 / 1.90 | 1.18 / 1.37 / 1.43 |
| report-Q15-100 | 8,668 / 7,826 / 7,222 | 0.62 / 0.50 / 0.36 | 1.33 / 1.15 / 1.34 | 1.10 / 0.91 / 1.07 |

[v47](long48-v47-profile.md) · [page-compared](long48-two-profile.md) · [compare-lines](long48-four-profile.md)
