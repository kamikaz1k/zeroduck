## Who handles the work after metadata pruning?

Medians across 1 instrumented calls with helper-phases per input and order after one warmup. The reader must match v47 and DuckDB. Claimed row groups must match DuckDB file metadata. The second order, when present, reverses the list of files as well as the list of queries.

Kept is the number of groups that pass metadata. Active counts producers with at least one such group. Last start is the time until every active producer reaches one. Scan includes worker launch and excludes ranking. Primary V1 page entries count calls into decoding, regardless of codec. Only eligible masked Snappy pages can use helpers.

The last three columns sum elapsed time across workers. Released covers the rest of the scan after each producer exits. Helper time can overlap this interval and includes scheduling delays. Join measures the time owners spend waiting for their helper team. These numbers describe concurrency and do not estimate CPU cycles or attainable speedup.

| Input | Order | Files | Opens | Groups | Kept | Active | Last start ms | Scan ms | Pool checks | Helpers | Helper pages | All pages | Released ms | Helper ms | Join ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original37 | original | 100 | 100 | 325 | 4 | 4 | 3.27 | 25.78 | 20 | 6 | 34 | 82 | 116.68 | 55.92 | 1.69 |
| original38 | original | 100 | 100 | 325 | 4 | 4 | 3.49 | 13.20 | 5 | 3 | 16 | 44 | 51.37 | 15.56 | 0.54 |
| Q37 | original | 100 | 100 | 325 | 4 | 4 | 2.33 | 28.96 | 20 | 6 | 33 | 259 | 143.04 | 65.77 | 4.66 |
| Q38 | original | 100 | 100 | 325 | 4 | 4 | 3.42 | 13.47 | 4 | 3 | 16 | 235 | 47.86 | 16.19 | 0.71 |
| URL-dense-SNAPPY-group | original | 4 | 32 | 32 | 32 | 8 | 11.90 | 340.29 | 220 | 2 | 4 | 354 | 31.06 | 6.10 | 0.02 |
| many-sparse-SNAPPY-group | original | 8 | 8 | 32 | 32 | 8 | 1.83 | 33.02 | 0 | 0 | 0 | 224 | 8.73 | 0.00 | 0.00 |

[helper48-pilot](helper48-pilot.csv) [answers](helper48-pilot.err) · [Packed hooks](../../../tests/check_helper_phases.py)
