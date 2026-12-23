### Ranking costs in v42

Medians of 10 instrumented calls per case in ms. The parent reads the virtual counter before launching workers, after waiting, at ranking entry and at final selection. These intervals exclude schema setup, CSV emission and process teardown. Distinct counts stop at the wait. The final column is the median of within-run ranking fractions.

| Case | Workers | After wait | Ranking | Total | Ranking share |
|---|---:|---:|---:|---:|---:|
| original37 | 22.77 | 0.02 | 1.69 | 24.64 | 6.6% |
| original38 | 10.22 | 0.01 | 0.23 | 10.45 | 2.2% |
| top8 | 29.36 | 0.02 | 3.10 | 32.38 | 9.0% |
| phrases8 | 26.96 | 0.00 | 0.00 | 26.96 | 0.0% |
| self-many-group | 53.24 | 0.02 | 1.98 | 55.18 | 3.5% |
| self-spread-group | 24.23 | 0.03 | 0.01 | 24.27 | 0.1% |
| many-dense-SNAPPY-group | 79.23 | 0.02 | 2.05 | 81.26 | 2.5% |
| rank-SearchPhrase-32 | 73.76 | 0.02 | 8.13 | 82.08 | 9.7% |
| rank-SearchPhrase-64 | 167.74 | 0.02 | 18.33 | 186.46 | 10.0% |
| phrases100 | 296.70 | 0.00 | 0.00 | 296.70 | 0.0% |
| top100 | 248.99 | 0.02 | 25.64 | 274.41 | 9.4% |

[Events](v42-phase.csv) · [Checksums](v42-phase.log)
