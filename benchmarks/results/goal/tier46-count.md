## How often each lookup leaves its starting range

Four primary probes precede a second run of 4, 16 or 32 slots. If
those all miss, the final run can wrap around the entire table.
All candidates check complete bytes and lengths on a matching tag.

The ratios below divide total probes by total lookups. The final
three columns show how many lookups entered the third range, averaged
over two repetitions per cell. A retry after a lost insertion race
counts as another probe. Producers can see different insertion orders.
The grouped DISTINCT driver checks that the reduction barrier repeats
the producer totals unchanged. Instrumented programs are excluded
from speed comparisons. Every query matched DuckDB.

| Query | Lookups | Probes, 4 | Probes, 16 | Probes, 32 | Final, 4 | Final, 16 | Final, 32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 66,471 | 52.74 | 52.48 | 51.86 | 61,053 | 52,927 | 42,093 |
| phrases8 | 999,596 | 1.09 | 1.09 | 1.10 | 0 | 0 | 0 |
| phrases100 | 10,690,705 | 2.49 | 2.50 | 2.50 | 32,913 | 71 | 0 |
| top100 | 10,689,790 | 2.50 | 2.50 | 2.51 | 32,949 | 70 | 0 |
| report-Q14-100 | 10,689,790 | 2.53 | 2.54 | 2.54 | 33,248 | 78 | 0 |
| report-Q15-100 | 10,689,790 | 2.54 | 2.54 | 2.54 | 33,040 | 72 | 0 |
| exact-URL-8 | 7,511,710 | 1.32 | 1.32 | 1.31 | 22 | 0 | 0 |
| large-8-exact | 8,389,128 | 3.72 | 3.80 | 3.80 | 196,281 | 6,488 | 294 |
| large-12-exact | 12,583,692 | 4.91 | 6.20 | 7.29 | 1,633,106 | 779,729 | 521,109 |
| large-17-exact | 17,826,897 | 6.23 | 10.37 | 15.69 | 5,627,106 | 5,257,808 | 5,243,832 |
| large-27-exact | 28,313,307 | 9.71 | 16.34 | 25.41 | 15,763,611 | 15,728,786 | 15,728,642 |

Large inputs contribute 1,048,576 new four-byte keys per file, plus
65 nonempty repeated rows. These sizes are independent of ClickBench.
The collision fixture forces 97 different keys down the same probe path.

[Counts](tier46-count.csv) · [Reader and output digests](tier46-count.err) · [Checks](../../../tests/check_tiered.py) · [Capacity log](tier46-limits.log) · [Wraparound](tier46-wrap.log) · [Fixture](../../vm/large_keys.py)

