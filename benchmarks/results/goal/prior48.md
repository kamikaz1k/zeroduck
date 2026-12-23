# Which engine ran immediately before a full list?

Every six-round block contains three of each ordered transition between different readers. This includes transitions between rounds, starting with the end of warmup. Medians below use the full measured pass or the indicated subset from it. Each engine reads all 18 filesets in sequence. The preceding engine refers to the whole list, including for the subsets.

The two columns on each side summarize disjoint observations. The ratio divides the two median elapsed times. It is a diagnostic for carryover. It does not adjust any score. Guest counters include other guest activity and may reflect cached reads on the host. Exposure uses the [untimed route checks](paths48.md) for the combined reader. The same six changed and twelve unchanged queries are used for the copy.

[controllists47](controllists47.md) · control-copy · 12 per transition  
[directlists48](directlists48.md) · direct-index · 12 per transition  
[prefetchlists48](prefetchlists48.md) · direct-index-next · 12 per transition  
[prefetchagain48](prefetchagain48.md) · direct-index-next · 12 per transition  

## control-copy · 12 lists per transition

| Queries | Engine | Previous A / B | Wall ms A / B | CPU ms A / B | Guest MiB A / B | Wall A / B |
|---|---|---|---:|---:|---:|---:|
| All | v47 | DuckDB / Trial | 4,782.4 / 4,730.3 | 30,532.3 / 29,849.1 | 1,743.2 / 1,938.2 | 1.011× |
| All | Trial | DuckDB / v47 | 4,213.5 / 5,260.5 | 26,748.5 / 32,780.9 | 1,782.0 / 1,930.6 | 0.801× |
| All | DuckDB | v47 / Trial | 9,025.7 / 9,078.3 | 67,637.4 / 66,697.0 | 3,533.8 / 3,448.1 | 0.994× |
| Changed | v47 | DuckDB / Trial | 3,045.0 / 2,701.3 | 21,614.0 / 18,955.6 | 109.4 / 223.1 | 1.127× |
| Changed | Trial | DuckDB / v47 | 2,699.7 / 3,436.4 | 18,704.4 / 23,217.8 | 157.4 / 302.7 | 0.786× |
| Changed | DuckDB | v47 / Trial | 4,752.6 / 4,614.9 | 35,428.6 / 35,252.1 | 382.1 / 265.4 | 1.030× |
| Unchanged | v47 | DuckDB / Trial | 1,854.4 / 2,098.7 | 8,910.2 / 10,953.2 | 1,640.5 / 1,642.8 | 0.884× |
| Unchanged | Trial | DuckDB / v47 | 1,646.9 / 1,620.6 | 8,581.6 / 9,640.1 | 1,696.2 / 1,619.1 | 1.016× |
| Unchanged | DuckDB | v47 / Trial | 3,543.5 / 4,384.9 | 25,328.2 / 31,496.5 | 3,241.1 / 2,950.8 | 0.808× |
| Q21 | v47 | DuckDB / Trial | 1,119.3 / 1,235.2 | 6,325.5 / 6,648.1 | 1,098.8 / 1,167.1 | 0.906× |
| Q21 | Trial | DuckDB / v47 | 954.7 / 991.3 | 4,893.0 / 5,068.2 | 1,235.2 / 1,171.0 | 0.963× |
| Q21 | DuckDB | v47 / Trial | 2,059.4 / 2,497.4 | 15,885.2 / 19,177.4 | 2,391.1 / 2,096.7 | 0.825× |
| Q9 | v47 | DuckDB / Trial | 492.3 / 402.5 | 3,183.4 / 2,659.1 | 23.3 / 53.7 | 1.223× |
| Q9 | Trial | DuckDB / v47 | 419.2 / 380.8 | 2,461.5 / 2,283.9 | 53.4 / 46.2 | 1.101× |
| Q9 | DuckDB | v47 / Trial | 565.1 / 604.5 | 4,234.8 / 4,545.4 | 54.5 / 47.4 | 0.935× |
| Q6 | v47 | DuckDB / Trial | 317.4 / 338.6 | 2,221.5 / 2,416.3 | 0.0 / 0.7 | 0.938× |
| Q6 | Trial | DuckDB / v47 | 338.3 / 306.7 | 2,315.7 / 2,262.5 | 0.1 / 0.1 | 1.103× |
| Q6 | DuckDB | v47 / Trial | 575.9 / 548.9 | 4,376.0 / 4,164.7 | 0.0 / 0.0 | 1.049× |
| Q13 | v47 | DuckDB / Trial | 388.7 / 443.3 | 2,863.5 / 2,990.0 | 0.1 / 0.0 | 0.877× |
| Q13 | Trial | DuckDB / v47 | 374.0 / 341.6 | 2,721.0 / 2,509.6 | 0.0 / 0.2 | 1.095× |
| Q13 | DuckDB | v47 / Trial | 605.8 / 670.8 | 4,636.2 / 5,097.4 | 29.1 / 2.2 | 0.903× |

### Same preceding engine or same type of reader

These are ratios of group medians. Rows include equal numbers of both transitions. The final column compares v47 after the trial with the trial after v47.

| Queries | v47 / trial after DuckDB | v47 / trial after the other reader |
|---|---:|---:|
| All | 1.135× | 0.899× |
| Changed | 1.128× | 0.786× |
| Untouched | 1.126× | 1.295× |
| Q21 | 1.172× | 1.246× |
| Q9 | 1.174× | 1.057× |
| Q6 | 0.938× | 1.104× |
| Q13 | 1.039× | 1.298× |

## direct-index · 12 lists per transition

| Queries | Engine | Previous A / B | Wall ms A / B | CPU ms A / B | Guest MiB A / B | Wall A / B |
|---|---|---|---:|---:|---:|---:|
| All | v47 | DuckDB / Trial | 6,058.5 / 4,691.3 | 40,280.4 / 28,674.0 | 1,728.4 / 1,668.6 | 1.291× |
| All | Trial | DuckDB / v47 | 5,008.7 / 3,806.7 | 31,668.3 / 24,099.9 | 1,695.2 / 1,724.8 | 1.316× |
| All | DuckDB | v47 / Trial | 8,346.8 / 8,732.8 | 62,622.3 / 64,965.1 | 3,758.6 / 3,504.3 | 0.956× |
| Changed | v47 | DuckDB / Trial | 3,726.5 / 2,756.1 | 26,141.1 / 18,413.1 | 64.3 / 134.4 | 1.352× |
| Changed | Trial | DuckDB / v47 | 2,592.9 / 2,265.8 | 17,614.2 / 15,358.1 | 82.4 / 327.7 | 1.144× |
| Changed | DuckDB | v47 / Trial | 4,681.7 / 4,456.9 | 35,545.1 / 33,677.7 | 587.6 / 339.8 | 1.050× |
| Unchanged | v47 | DuckDB / Trial | 1,944.3 / 1,738.5 | 11,561.6 / 8,984.7 | 1,629.0 / 1,412.6 | 1.118× |
| Unchanged | Trial | DuckDB / v47 | 2,159.7 / 1,579.4 | 11,482.2 / 8,733.8 | 1,533.7 / 1,593.5 | 1.367× |
| Unchanged | DuckDB | v47 / Trial | 3,398.8 / 4,449.6 | 24,382.2 / 31,907.2 | 3,203.1 / 3,162.1 | 0.764× |
| Q21 | v47 | DuckDB / Trial | 1,340.1 / 1,228.2 | 7,879.5 / 5,893.1 | 1,069.5 / 896.1 | 1.091× |
| Q21 | Trial | DuckDB / v47 | 1,363.0 / 1,020.1 | 8,068.1 / 5,611.6 | 1,079.1 / 990.1 | 1.336× |
| Q21 | DuckDB | v47 / Trial | 2,147.5 / 2,843.3 | 16,269.6 / 21,928.7 | 2,619.9 / 2,270.1 | 0.755× |
| Q9 | v47 | DuckDB / Trial | 359.3 / 428.3 | 2,348.3 / 2,561.9 | 42.0 / 36.2 | 0.839× |
| Q9 | Trial | DuckDB / v47 | 375.3 / 309.3 | 2,326.7 / 1,970.3 | 49.2 / 46.0 | 1.213× |
| Q9 | DuckDB | v47 / Trial | 599.6 / 610.3 | 4,583.9 / 4,691.2 | 50.0 / 43.8 | 0.982× |
| Q6 | v47 | DuckDB / Trial | 606.1 / 298.2 | 4,236.8 / 2,159.9 | 0.0 / 0.0 | 2.033× |
| Q6 | Trial | DuckDB / v47 | 487.3 / 371.4 | 3,476.9 / 2,524.0 | 0.1 / 0.0 | 1.312× |
| Q6 | DuckDB | v47 / Trial | 479.4 / 545.1 | 3,640.3 / 4,138.3 | 0.0 / 0.0 | 0.879× |
| Q13 | v47 | DuckDB / Trial | 729.3 / 432.2 | 5,482.3 / 2,926.2 | 0.1 / 0.0 | 1.687× |
| Q13 | Trial | DuckDB / v47 | 398.8 / 375.1 | 2,867.9 / 2,759.0 | 0.2 / 0.0 | 1.063× |
| Q13 | DuckDB | v47 / Trial | 703.9 / 747.9 | 5,349.6 / 5,661.4 | 7.2 / 0.0 | 0.941× |

### Same preceding engine or same type of reader

These are ratios of group medians. Rows include equal numbers of both transitions. The final column compares v47 after the trial with the trial after v47.

| Queries | v47 / trial after DuckDB | v47 / trial after the other reader |
|---|---:|---:|
| All | 1.210× | 1.232× |
| Changed | 1.437× | 1.216× |
| Untouched | 0.900× | 1.101× |
| Q21 | 0.983× | 1.204× |
| Q9 | 0.957× | 1.385× |
| Q6 | 1.244× | 0.803× |
| Q13 | 1.829× | 1.152× |

## direct-index-next · 24 lists per transition

| Queries | Engine | Previous A / B | Wall ms A / B | CPU ms A / B | Guest MiB A / B | Wall A / B |
|---|---|---|---:|---:|---:|---:|
| All | v47 | DuckDB / Trial | 5,539.1 / 5,025.6 | 34,592.5 / 30,082.7 | 1,638.1 / 1,403.4 | 1.102× |
| All | Trial | DuckDB / v47 | 4,474.6 / 3,915.0 | 28,627.1 / 24,662.2 | 1,684.5 / 1,542.9 | 1.143× |
| All | DuckDB | v47 / Trial | 11,148.7 / 9,528.6 | 82,883.1 / 71,966.2 | 3,390.2 / 3,232.8 | 1.170× |
| Changed | v47 | DuckDB / Trial | 3,400.4 / 2,756.0 | 23,393.8 / 19,290.1 | 64.8 / 210.2 | 1.234× |
| Changed | Trial | DuckDB / v47 | 2,282.6 / 2,355.1 | 16,011.8 / 16,188.8 | 81.3 / 161.4 | 0.969× |
| Changed | DuckDB | v47 / Trial | 6,388.8 / 5,395.0 | 48,176.6 / 40,240.6 | 369.8 / 279.3 | 1.184× |
| Unchanged | v47 | DuckDB / Trial | 2,315.6 / 1,754.0 | 12,494.8 / 9,916.6 | 1,571.2 / 1,008.8 | 1.320× |
| Unchanged | Trial | DuckDB / v47 | 1,896.2 / 1,631.7 | 9,759.6 / 7,822.0 | 1,492.9 / 1,251.5 | 1.162× |
| Unchanged | DuckDB | v47 / Trial | 4,530.4 / 4,108.9 | 33,310.3 / 27,805.2 | 2,997.9 / 2,930.0 | 1.103× |
| Q21 | v47 | DuckDB / Trial | 1,433.2 / 1,083.8 | 7,806.2 / 6,249.6 | 1,088.8 / 758.4 | 1.322× |
| Q21 | Trial | DuckDB / v47 | 1,113.2 / 983.9 | 5,613.1 / 4,693.9 | 1,095.6 / 979.4 | 1.131× |
| Q21 | DuckDB | v47 / Trial | 2,551.6 / 2,381.1 | 18,793.0 / 17,073.7 | 2,202.4 / 2,252.5 | 1.072× |
| Q9 | v47 | DuckDB / Trial | 458.3 / 450.6 | 2,741.2 / 2,719.3 | 40.7 / 47.0 | 1.017× |
| Q9 | Trial | DuckDB / v47 | 302.6 / 315.6 | 1,950.9 / 1,922.9 | 43.7 / 22.9 | 0.959× |
| Q9 | DuckDB | v47 / Trial | 581.0 / 685.9 | 4,421.5 / 5,237.3 | 38.8 / 25.7 | 0.847× |
| Q6 | v47 | DuckDB / Trial | 331.8 / 340.8 | 2,379.1 / 2,449.5 | 0.0 / 0.7 | 0.973× |
| Q6 | Trial | DuckDB / v47 | 333.0 / 358.1 | 2,428.1 / 2,550.4 | 0.0 / 1.7 | 0.930× |
| Q6 | DuckDB | v47 / Trial | 578.0 / 539.0 | 4,356.1 / 4,115.7 | 0.0 / 0.0 | 1.072× |
| Q13 | v47 | DuckDB / Trial | 429.7 / 384.7 | 3,148.1 / 2,682.4 | 0.0 / 1.5 | 1.117× |
| Q13 | Trial | DuckDB / v47 | 343.1 / 343.8 | 2,452.2 / 2,350.5 | 0.0 / 0.9 | 0.998× |
| Q13 | DuckDB | v47 / Trial | 853.8 / 545.5 | 6,461.7 / 4,096.4 | 9.5 / 0.0 | 1.565× |

### Same preceding engine or same type of reader

These are ratios of group medians. Rows include equal numbers of both transitions. The final column compares v47 after the trial with the trial after v47.

| Queries | v47 / trial after DuckDB | v47 / trial after the other reader |
|---|---:|---:|
| All | 1.238× | 1.284× |
| Changed | 1.490× | 1.170× |
| Untouched | 1.221× | 1.075× |
| Q21 | 1.287× | 1.102× |
| Q9 | 1.514× | 1.428× |
| Q6 | 0.996× | 0.952× |
| Q13 | 1.252× | 1.119× |

