## Composite lookup counters

Medians across repeated eight-producer queries, separate from latency tests. The layouts vary minimum byte record size and the mixing of the record address with the integer. An overflow means that the first four probe slots did not resolve the key. Collisions still require exact comparison of both fields.

| Case | Layout | Runs | Lookups | Probes | Probes per lookup | Overflow | Tag hits |
|---|---|---:|---:|---:|---:|---:|---:|
| composite-wide | 64 original | 4 | 1,054,211 | 1,397,448 | 1.326 | 12,030 | 370,708 |
| composite-wide | 32 original | 4 | 1,054,211 | 1,663,668 | 1.578 | 28,795 | 636,923 |
| composite-wide | 32 mixed | 4 | 1,054,211 | 1,220,378 | 1.158 | 2,535 | 193,640 |
| composite-wide | 64 mixed | 4 | 1,054,211 | 1,220,621 | 1.158 | 2,584 | 193,880 |
| composite-one | 64 original | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-one | 32 original | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-one | 32 mixed | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-one | 64 mixed | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-hot | 64 original | 4 | 30,788 | 30,789 | 1.000 | 0 | 30,554 |
| composite-hot | 32 original | 4 | 30,788 | 30,792 | 1.000 | 0 | 30,554 |
| composite-hot | 32 mixed | 4 | 30,788 | 30,792 | 1.000 | 0 | 30,554 |
| composite-hot | 64 mixed | 4 | 30,788 | 30,789 | 1.000 | 0 | 30,554 |
| composite-sparse | 64 original | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-sparse | 32 original | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-sparse | 32 mixed | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| composite-sparse | 64 mixed | 4 | 1,120 | 1,120 | 1.000 | 0 | 1,119 |
| report-Q15-8 | 64 original | 4 | 100,882 | 101,342 | 1.005 | 0 | 62,822 |
| report-Q15-8 | 32 original | 4 | 100,520 | 100,843 | 1.003 | 0 | 62,370 |
| report-Q15-8 | 32 mixed | 4 | 101,130 | 101,427 | 1.003 | 0 | 62,956 |
| report-Q15-8 | 64 mixed | 4 | 100,569 | 100,865 | 1.003 | 0 | 62,429 |
| report-Q15-100 | 64 original | 4 | 2,173,698 | 2,263,596 | 1.041 | 106 | 1,736,050 |
| report-Q15-100 | 32 original | 4 | 2,173,072 | 2,265,764 | 1.043 | 116 | 1,734,738 |
| report-Q15-100 | 32 mixed | 4 | 2,166,959 | 2,250,860 | 1.039 | 89 | 1,728,866 |
| report-Q15-100 | 64 mixed | 4 | 2,175,899 | 2,255,108 | 1.036 | 77 | 1,735,302 |
| mix-dense | 64 original | 3 | 513,885 | 516,911 | 1.006 | 0 | 510,072 |
| mix-dense | 32 original | 3 | 513,881 | 516,789 | 1.006 | 0 | 510,024 |
| mix-dense | 32 mixed | 3 | 513,882 | 517,065 | 1.006 | 0 | 510,163 |
| mix-dense | 64 mixed | 3 | 513,889 | 516,987 | 1.006 | 0 | 509,965 |
| mix-low | 64 original | 3 | 521,142 | 558,250 | 1.071 | 110 | 1,262 |
| mix-low | 32 original | 3 | 521,142 | 557,950 | 1.071 | 101 | 1,262 |
| mix-low | 32 mixed | 3 | 521,142 | 557,796 | 1.070 | 94 | 1,262 |
| mix-low | 64 mixed | 3 | 521,142 | 558,157 | 1.071 | 94 | 1,263 |
| mix-high | 64 original | 3 | 521,492 | 558,726 | 1.071 | 98 | 38,718 |
| mix-high | 32 original | 3 | 521,492 | 569,641 | 1.092 | 186 | 49,632 |
| mix-high | 32 mixed | 3 | 521,492 | 558,156 | 1.070 | 104 | 38,148 |
| mix-high | 64 mixed | 3 | 521,492 | 558,656 | 1.071 | 105 | 38,650 |
| mix-both | 64 original | 3 | 521,640 | 551,977 | 1.058 | 51 | 1,644 |
| mix-both | 32 original | 3 | 521,640 | 552,923 | 1.060 | 96 | 1,644 |
| mix-both | 32 mixed | 3 | 521,640 | 557,997 | 1.070 | 86 | 1,644 |
| mix-both | 64 mixed | 3 | 521,640 | 558,055 | 1.070 | 85 | 1,644 |
| mix-many | 64 original | 3 | 421,650 | 445,141 | 1.056 | 31 | 0 |
| mix-many | 32 original | 3 | 421,650 | 445,211 | 1.056 | 40 | 0 |
| mix-many | 32 mixed | 3 | 421,650 | 445,233 | 1.056 | 34 | 0 |
| mix-many | 64 mixed | 3 | 421,650 | 445,044 | 1.055 | 35 | 0 |
| mix-long | 64 original | 3 | 521,396 | 558,113 | 1.070 | 103 | 1,406 |
| mix-long | 32 original | 3 | 521,396 | 558,274 | 1.071 | 104 | 1,406 |
| mix-long | 32 mixed | 3 | 521,396 | 558,012 | 1.070 | 97 | 1,412 |
| mix-long | 64 mixed | 3 | 521,396 | 558,562 | 1.071 | 111 | 1,412 |

[Original controls](mix-counts.csv) · [New distributions](mix-holdout.csv) · [Timings in forward order](keys-mix64-varied.md) · [Reverse order](keys-mix64-variedB.md)
