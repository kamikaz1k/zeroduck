# First slots with two vector accumulators

Every eligible byte position varies across 4,096 keys. Each row below summarizes the worst positions and orders across three mutation widths. A full comparison still follows a matching slot tag. This study checks distribution independently of query time.

| Starting length | Reader | Tests | Fewest slots | Peak | Above four |
|---:|---|---:|---:|---:|---:|
| 32 | v47 | 6,158 | 128 | 32 | 32 |
| 32 | stripe-dual | 6,158 | 2,048 | 2 | 0 |
| 32 | vector-wide | 6,158 | 2,048 | 4 | 0 |
| 64 | v47 | 4,658 | 128 | 32 | 16 |
| 64 | stripe-dual | 4,658 | 2,048 | 2 | 0 |
| 64 | vector-wide | 4,658 | 2,048 | 4 | 0 |
| 128 | v47 | 2,266 | 128 | 32 | 4 |
| 128 | stripe-dual | 2,266 | 2,048 | 2 | 0 |
| 128 | vector-wide | 2,266 | 2,048 | 4 | 0 |

Across 6,158 inputs, 445 had a repeated vector slot and tag pair. 48 had a duplicate full vector hash.

[vector48-buckets.csv](vector48-buckets.csv) · [Independent oracle](../../vm/vector_data.py) · [Distribution test](../../vm/vector_report.py)
