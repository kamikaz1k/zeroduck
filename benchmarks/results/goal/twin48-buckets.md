# Keeping both halves of the long-key hash until finalization

The two readers use identical vector blocks and differ only in the final combination. Single takes the exclusive OR of both blocks and runs the scalar mixing step once. Double uses that step on each half in turn. Each position varies 4,096 keys, in both byte orders, for three widths. The separate checks use 65,536 repeated or mirrored words per case. The tag comparison includes the first slot. The last column counts the excess keys that share a full hash with an earlier key within each test. A repeated hash can increase work but all matches still require exact byte equality.

| Cases | Finalization | Tests | Fewest slots | Peak | With repeated tag | With repeated hash | Excess keys |
|---|---|---:|---:|---:|---:|---:|---:|
| ≥32 B | Single | 6,158 | 2,048 | 4 | 445 | 48 | 202 |
| ≥32 B | Double | 6,158 | 2,048 | 4 | 327 | 1 | 1 |
| ≥64 B | Single | 4,658 | 2,048 | 4 | 309 | 21 | 74 |
| ≥64 B | Double | 4,658 | 2,048 | 4 | 246 | 1 | 1 |
| ≥128 B | Single | 2,266 | 2,048 | 4 | 122 | 4 | 13 |
| ≥128 B | Double | 2,266 | 2,048 | 4 | 126 | 1 | 1 |
| Repeat | Single | 9 | 32,947 | 74 | 9 | 7 | 32,828 |
| Repeat | Double | 9 | 64,974 | 3 | 9 | 0 | 0 |
| Mirror | Single | 9 | 65,006 | 3 | 9 | 0 | 0 |
| Mirror | Double | 9 | 64,990 | 4 | 9 | 0 | 0 |

[Single](vector48-buckets.csv) · [Double](twin48-buckets.csv) · [Repeated words](twin48-repeated.csv) · [Scalar reference](../../vm/vector_data.py) · [Packed checks](../../../tests/check_twin_hash.py)
