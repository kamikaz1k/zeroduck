# Which reader ran first?

Each direction contains the same number of every ordering. First here means the earlier of the two ZeroLang readers. DuckDB can run before, between or after them. The comparison includes all complete 18-query passes. It makes no corrections for their order or conditions.

Each time ratio is a median of paired total times for the indicated queries. CPU and guest reads include other work inside the guest. Reads are medians in MiB for v47 and the trial. Wins count passes where the trial was faster than v47. Goal counts show how often each reader took at most half the DuckDB time.

The six changed queries reached one or more of the three operations in [separate diagnostics](paths48.md). The other twelve reached none. Use these same subsets on the identical copies and on the two-change trial. They describe exposure in the three-change reader only. Small subsets and order differences are descriptive.

## [control-copy](controllists47.md) · controllists47

| Queries | Position | v47 / trial | CPU v47 / trial | Reads | v47 vs DuckDB | Trial vs DuckDB | Wins | Goal v47 → trial |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Trial first | 1.071× | 1.050× | 1659.6 / 1782.0 | 2.238× | 2.208× | 7/12 | 7 → 7 |
| All | v47 first | 1.054× | 1.010× | 1826.5 / 1754.3 | 1.491× | 1.987× | 7/12 | 4 → 6 |
| All | All | 1.068× | 1.012× | 1743.2 / 1782.0 | 1.888× | 2.075× | 14/24 | 11 → 13 |
| Changed | Trial first | 1.006× | 1.007× | 181.3 / 206.3 | 2.310× | 2.051× | 6/12 | 8 → 7 |
| Changed | v47 first | 0.905× | 0.868× | 194.3 / 268.3 | 1.508× | 1.619× | 5/12 | 3 → 4 |
| Changed | All | 0.951× | 0.902× | 194.3 / 239.9 | 1.800× | 1.734× | 11/24 | 11 → 11 |
| Untouched | Trial first | 1.100× | 1.196× | 1510.8 / 1696.2 | 2.055× | 2.380× | 10/12 | 6 → 9 |
| Untouched | v47 first | 1.232× | 1.326× | 1695.7 / 1630.3 | 1.700× | 2.172× | 9/12 | 4 → 7 |
| Untouched | All | 1.127× | 1.220× | 1640.5 / 1696.2 | 1.886× | 2.290× | 19/24 | 10 → 16 |

## [direct-index](directlists48.md) · directlists48

| Queries | Position | v47 / trial | CPU v47 / trial | Reads | v47 vs DuckDB | Trial vs DuckDB | Wins | Goal v47 → trial |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Trial first | 1.038× | 1.022× | 1713.4 / 1730.3 | 2.001× | 2.069× | 7/12 | 6 → 6 |
| All | v47 first | 1.133× | 1.149× | 1697.1 / 1655.4 | 1.544× | 1.885× | 8/12 | 2 → 5 |
| All | All | 1.045× | 1.069× | 1703.4 / 1695.2 | 1.729× | 1.969× | 15/24 | 8 → 11 |
| Changed | Trial first | 1.068× | 1.051× | 105.7 / 140.1 | 1.762× | 2.012× | 7/12 | 4 → 6 |
| Changed | v47 first | 1.301× | 1.329× | 86.5 / 176.9 | 1.106× | 1.811× | 10/12 | 2 → 4 |
| Changed | All | 1.082× | 1.134× | 100.9 / 167.3 | 1.514× | 1.893× | 17/24 | 6 → 10 |
| Untouched | Trial first | 0.893× | 0.878× | 1412.6 / 1539.9 | 2.272× | 1.993× | 5/12 | 8 → 6 |
| Untouched | v47 first | 0.968× | 0.954× | 1629.0 / 1533.7 | 2.176× | 2.112× | 5/12 | 8 → 7 |
| Untouched | All | 0.931× | 0.947× | 1552.8 / 1533.7 | 2.226× | 2.043× | 10/24 | 16 → 13 |

## [direct-index-next](prefetchlists48.md) · prefetchlists48

| Queries | Position | v47 / trial | CPU v47 / trial | Reads | v47 vs DuckDB | Trial vs DuckDB | Wins | Goal v47 → trial |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Trial first | 1.090× | 1.151× | 1418.0 / 1568.5 | 1.888× | 2.041× | 8/12 | 6 → 7 |
| All | v47 first | 1.511× | 1.509× | 1699.5 / 1547.7 | 1.668× | 2.478× | 11/12 | 4 → 10 |
| All | All | 1.214× | 1.265× | 1510.0 / 1547.7 | 1.747× | 2.391× | 19/24 | 10 → 17 |
| Changed | Trial first | 1.166× | 1.232× | 309.7 / 82.2 | 1.687× | 2.214× | 9/12 | 4 → 7 |
| Changed | v47 first | 1.212× | 1.310× | 146.8 / 175.5 | 1.777× | 2.117× | 9/12 | 4 → 8 |
| Changed | All | 1.207× | 1.310× | 204.5 / 128.6 | 1.731× | 2.130× | 18/24 | 8 → 15 |
| Untouched | Trial first | 0.877× | 0.936× | 1225.5 / 1492.0 | 2.541× | 1.931× | 5/12 | 7 → 6 |
| Untouched | v47 first | 1.535× | 1.822× | 1620.9 / 1433.8 | 1.817× | 2.925× | 11/12 | 4 → 10 |
| Untouched | All | 1.268× | 1.308× | 1404.5 / 1433.8 | 1.832× | 2.258× | 16/24 | 11 → 16 |

## [direct-index-next](prefetchagain48.md) · prefetchagain48

| Queries | Position | v47 / trial | CPU v47 / trial | Reads | v47 vs DuckDB | Trial vs DuckDB | Wins | Goal v47 → trial |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Trial first | 1.048× | 1.071× | 1329.1 / 1633.2 | 2.389× | 2.470× | 7/12 | 9 → 10 |
| All | v47 first | 1.332× | 1.409× | 1437.1 / 1513.6 | 1.602× | 1.959× | 9/12 | 3 → 5 |
| All | All | 1.101× | 1.114× | 1377.7 / 1633.2 | 1.999× | 2.161× | 16/24 | 12 → 15 |
| Changed | Trial first | 1.071× | 1.092× | 89.6 / 83.5 | 2.106× | 2.264× | 8/12 | 6 → 7 |
| Changed | v47 first | 1.335× | 1.315× | 72.7 / 117.0 | 1.855× | 1.735× | 7/12 | 5 → 5 |
| Changed | All | 1.134× | 1.164× | 85.7 / 95.2 | 1.900× | 1.953× | 15/24 | 11 → 12 |
| Untouched | Trial first | 0.935× | 1.014× | 1256.0 / 1521.8 | 2.551× | 2.551× | 5/12 | 11 → 8 |
| Untouched | v47 first | 1.393× | 1.653× | 1392.0 / 1319.9 | 1.665× | 2.247× | 9/12 | 5 → 8 |
| Untouched | All | 1.150× | 1.193× | 1342.5 / 1435.3 | 2.314× | 2.315× | 14/24 | 16 → 16 |

