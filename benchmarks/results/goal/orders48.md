# Mac load and paging during matched v47 controls

Every completed comparison of v47, a second reader and DuckDB contributes two orders. The observations below use v47 and DuckDB only. Every answer, digest and timing order is checked before aggregation. The other reader varies, and can affect subsequent measurements.

Within each direction, rank orders by the median of their one-minute load readings and split at the midpoint. Repeat independently with swap-out MiB per second. The upper half gets the extra order when the count is odd. Break ties by study name. Both halves count in the [complete scores](distance48.md).

Each row reports the median across orders of their per-order medians, including the median paired speedup per order. Only the last column counts individual passes. Peak and swapped MiB show the median over orders of the highest sampled load and total page volume, respectively. Host counters include all applications, guest startup, warmup and measurement. Guest reads are cgroup block reads during timed calls. The engines can themselves affect these quantities. A difference cannot establish causation.

## 18 queries

| Orders | Count | Load | Peak | MiB/s out | Swapped MiB | v47 ms | DuckDB ms | v47 read MiB | DuckDB read MiB | Paired | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 14 | 19.81 | 26.16 | 2.95 | 795 | 5,058.3 | 9,977.1 | 1,626.0 | 3,362.4 | 2.020× | 78/168 |
| Lower load | 6 | 18.61 | 24.38 | 1.31 | 363 | 4,951.1 | 9,337.0 | 1,580.6 | 3,534.3 | 1.857× | 28/72 |
| Higher load | 8 | 22.78 | 34.47 | 8.51 | 2,442 | 5,675.2 | 10,518.3 | 1,786.9 | 3,347.8 | 2.055× | 50/96 |
| Lower swap | 6 | 19.45 | 24.38 | 0.92 | 242 | 4,861.6 | 9,145.1 | 1,580.6 | 3,424.8 | 1.857× | 28/72 |
| Higher swap | 8 | 22.78 | 34.47 | 8.51 | 2,442 | 5,675.2 | 10,518.3 | 1,748.2 | 3,347.8 | 2.054× | 50/96 |
| [controllists47-a](controllists47-a-load.csv) | 1 | 18.89 | 28.71 | 2.03 | 586 | 5,785.9 | 10,742.6 | 2,292.2 | 3,500.5 | 2.057× | 6/12 |
| [controllists47-b](controllists47-b-load.csv) | 1 | 22.47 | 26.37 | 4.17 | 1,004 | 4,402.9 | 7,481.7 | 1,413.0 | 3,351.2 | 1.815× | 5/12 |
| [directlists48-a](directlists48-a-load.csv) | 1 | 16.99 | 21.07 | 0.01 | 2 | 4,750.5 | 8,166.8 | 1,839.0 | 3,751.8 | 1.729× | 2/12 |
| [directlists48-b](directlists48-b-load.csv) | 1 | 19.77 | 24.06 | 0.88 | 232 | 4,897.3 | 8,754.4 | 1,322.2 | 3,589.0 | 1.862× | 6/12 |
| [freshlists47-a](freshlists47-a-load.csv) | 1 | 18.09 | 26.18 | 1.67 | 477 | 5,004.9 | 8,764.2 | 2,045.0 | 3,370.1 | 1.852× | 4/12 |
| [freshlists47-b](freshlists47-b-load.csv) | 1 | 19.91 | 24.96 | 3.87 | 1,054 | 4,825.9 | 11,604.2 | 1,317.7 | 3,479.6 | 2.216× | 6/12 |
| [main-lend48-a](main-lend48-a-load.csv) | 1 | 19.10 | 26.13 | 18.70 | 5,573 | 5,641.9 | 10,294.1 | 2,218.5 | 3,811.0 | 1.753× | 5/12 |
| [main-lend48-b](main-lend48-b-load.csv) | 1 | 38.42 | 109.80 | 11.54 | 3,134 | 4,610.0 | 9,353.2 | 1,129.7 | 3,113.6 | 2.054× | 8/12 |
| [main-lent48-a](main-lent48-a-load.csv) | 1 | 23.09 | 41.40 | 23.43 | 10,169 | 7,283.3 | 15,603.2 | 2,160.8 | 3,344.4 | 2.109× | 6/12 |
| [main-lent48-b](main-lent48-b-load.csv) | 1 | 35.53 | 45.18 | 20.22 | 8,413 | 6,005.0 | 17,975.6 | 726.0 | 3,230.6 | 3.080× | 8/12 |
| [prefetchagain48-a](prefetchagain48-a-load.csv) | 1 | 16.39 | 20.29 | 1.80 | 485 | 5,111.7 | 10,044.5 | 2,083.4 | 3,633.8 | 2.055× | 7/12 |
| [prefetchagain48-b](prefetchagain48-b-load.csv) | 1 | 23.44 | 40.23 | 5.48 | 1,751 | 5,708.5 | 14,156.9 | 906.3 | 3,125.4 | 1.985× | 5/12 |
| [prefetchlists48-a](prefetchlists48-a-load.csv) | 1 | 19.85 | 22.65 | 0.88 | 234 | 4,563.9 | 9,526.0 | 2,247.2 | 3,354.7 | 2.056× | 7/12 |
| [prefetchlists48-b](prefetchlists48-b-load.csv) | 1 | 19.12 | 24.70 | 0.96 | 250 | 5,598.9 | 9,909.7 | 1,105.2 | 3,079.8 | 1.613× | 3/12 |

## 14 queries

| Orders | Count | Load | Peak | MiB/s out | Swapped MiB | v47 ms | DuckDB ms | v47 read MiB | DuckDB read MiB | Paired | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 18 | 16.35 | 18.07 | 0.00 | 0 | 622.2 | 1,084.5 | 0.0 | 0.0 | 1.706× | 42/204 |
| Lower load | 8 | 13.60 | 14.59 | 0.00 | 0 | 593.6 | 1,024.7 | 0.0 | 0.0 | 1.754× | 21/96 |
| Higher load | 10 | 20.02 | 20.88 | 0.00 | 0 | 655.4 | 1,121.5 | 0.0 | 0.0 | 1.688× | 21/108 |
| Lower swap | 8 | 16.89 | 19.12 | 0.00 | 0 | 651.1 | 1,095.4 | 0.0 | 0.0 | 1.684× | 10/84 |
| Higher swap | 10 | 16.15 | 16.93 | 0.96 | 33 | 592.0 | 1,034.1 | 0.0 | 0.0 | 1.776× | 32/120 |
| [alternate-again48-a](alternate-again48-a-load.csv) | 1 | 16.53 | 18.88 | 0.00 | 0 | 651.0 | 1,031.5 | 0.0 | 0.0 | 1.580× | 2/12 |
| [alternate-again48-b](alternate-again48-b-load.csv) | 1 | 13.75 | 14.14 | 0.00 | 0 | 620.6 | 1,117.5 | 0.0 | 0.0 | 1.786× | 4/12 |
| [alternate-control47-a](alternate-control47-a-load.csv) | 1 | 17.24 | 19.36 | 0.00 | 0 | 726.4 | 1,207.3 | 0.0 | 0.0 | 1.688× | 1/6 |
| [alternate-control47-b](alternate-control47-b-load.csv) | 1 | 20.22 | 20.93 | 0.00 | 0 | 807.8 | 1,140.5 | 0.0 | 0.0 | 1.442× | 0/6 |
| [alternate-counter48-a](alternate-counter48-a-load.csv) | 1 | 22.69 | 26.05 | 0.00 | 0 | 624.8 | 1,102.5 | 0.0 | 0.0 | 1.688× | 2/12 |
| [alternate-counter48-b](alternate-counter48-b-load.csv) | 1 | 18.07 | 20.06 | 0.00 | 0 | 659.8 | 1,088.2 | 0.0 | 0.0 | 1.552× | 1/12 |
| [alternate-direct-list48-a](alternate-direct-list48-a-load.csv) | 1 | 19.82 | 20.83 | 5.36 | 227 | 623.9 | 1,171.7 | 0.0 | 0.0 | 1.883× | 5/12 |
| [alternate-direct-list48-b](alternate-direct-list48-b-load.csv) | 1 | 20.51 | 22.77 | 1.91 | 66 | 551.4 | 987.3 | 0.0 | 0.0 | 1.766× | 0/12 |
| [alternate-lend48-a](alternate-lend48-a-load.csv) | 1 | 6.80 | 7.58 | 0.00 | 0 | 594.0 | 983.6 | 0.0 | 0.0 | 1.686× | 0/12 |
| [alternate-lend48-b](alternate-lend48-b-load.csv) | 1 | 8.91 | 11.22 | 0.00 | 0 | 651.2 | 1,065.8 | 0.0 | 0.0 | 1.682× | 0/12 |
| [alternate-lent48-a](alternate-lent48-a-load.csv) | 1 | 22.56 | 23.83 | 15.77 | 921 | 830.3 | 1,662.2 | 0.0 | 0.0 | 2.078× | 7/12 |
| [alternate-lent48-b](alternate-lent48-b-load.csv) | 1 | 21.30 | 22.96 | 0.00 | 0 | 699.9 | 1,181.6 | 0.0 | 0.0 | 1.703× | 3/12 |
| [alternate-prefetch-list48-a](alternate-prefetch-list48-a-load.csv) | 1 | 16.17 | 17.27 | 2.18 | 77 | 593.2 | 979.8 | 0.0 | 0.0 | 1.723× | 4/12 |
| [alternate-prefetch-list48-b](alternate-prefetch-list48-b-load.csv) | 1 | 13.44 | 15.09 | 0.00 | 0 | 590.9 | 1,112.8 | 0.0 | 0.0 | 1.861× | 3/12 |
| [alternate-quiet48-a](alternate-quiet48-a-load.csv) | 1 | 13.94 | 15.04 | 4.63 | 151 | 589.0 | 979.4 | 0.0 | 0.0 | 1.708× | 2/12 |
| [alternate-quiet48-b](alternate-quiet48-b-load.csv) | 1 | 13.33 | 13.57 | 0.00 | 0 | 529.7 | 957.5 | 0.0 | 0.0 | 1.786× | 3/12 |
| [alternate-sign48-a](alternate-sign48-a-load.csv) | 1 | 15.09 | 15.59 | 0.00 | 0 | 618.3 | 1,080.8 | 0.0 | 0.0 | 1.835× | 5/12 |
| [alternate-sign48-b](alternate-sign48-b-load.csv) | 1 | 16.12 | 16.59 | 0.00 | 0 | 570.0 | 926.8 | 0.0 | 0.0 | 1.644× | 0/12 |

[Analysis](../../vm/order_pressure.py) · [Checks](../../../tests/check_order_pressure.py)
