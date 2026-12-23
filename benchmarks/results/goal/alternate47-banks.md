## Byte lookups by probe range

Counts per run averaged across repetitions. The diagnostic reader checks every result against DuckDB. The second range combines two blocks of four million slots each. A tag match still needs exact length and byte comparison. A lost publication causes one more probe. These counters are collected separately from latency.

| Case | Reader | Runs | Lookups | New keys | Probes per lookup | Past first four | Past eight | Wrong tag | Wrong length | Different bytes | Lost races |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| check-pages | count-tags | 4 | 1,327,768 | 857,328 | 1.12 | 0.1% | 0.00% | 154,877 | 4,933 | 8 | 0 |
| check-original | count-tags | 4 | 1,327,768 | 857,328 | 1.12 | 0.1% | 0.00% | 155,494 | 4,988 | 10 | 0 |
| check-titles | count-tags | 4 | 5,762,166 | 1,206,610 | 1.11 | 0.2% | 0.00% | 609,018 | 34,505 | 59 | 3 |
| check-minor | count-tags | 4 | 1,238 | 60 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 5 |
| check-country | count-tags | 4 | 1,152 | 80 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 1 |
| check-visitors | count-tags | 4 | 5,762,166 | 1,206,610 | 1.11 | 0.2% | 0.00% | 623,320 | 34,959 | 60 | 2 |
| check-campaign | count-tags | 4 | 2,675 | 878 | 1.00 | 0.0% | 0.00% | 0 | 0 | 0 | 8 |

| Case | Reader | Range | Probes | Rejected by tag | Tags equal | Lengths equal | Existing hits | New keys | Lost races |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| check-pages | count-tags | 1 | 1,485,976 | 154,839 | 474,895 | 469,962 | 469,954 | 856,242 | 0 |
| check-pages | count-tags | 2 | 1,610 | 38 | 486 | 486 | 486 | 1,086 | 0 |
| check-pages | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-original | count-tags | 1 | 1,486,445 | 155,378 | 474,832 | 469,845 | 469,836 | 856,234 | 0 |
| check-original | count-tags | 2 | 1,814 | 115 | 604 | 604 | 604 | 1,094 | 0 |
| check-original | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-titles | count-tags | 1 | 6,394,174 | 608,484 | 4,584,385 | 4,549,901 | 4,549,842 | 1,201,302 | 3 |
| check-titles | count-tags | 2 | 11,577 | 534 | 5,735 | 5,714 | 5,714 | 5,308 | 0 |
| check-titles | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-minor | count-tags | 1 | 1,243 | 0 | 1,178 | 1,178 | 1,178 | 60 | 5 |
| check-minor | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-minor | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-country | count-tags | 1 | 1,153 | 0 | 1,072 | 1,072 | 1,072 | 80 | 1 |
| check-country | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-country | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-visitors | count-tags | 1 | 6,408,760 | 622,804 | 4,584,648 | 4,549,711 | 4,549,652 | 1,201,306 | 2 |
| check-visitors | count-tags | 2 | 11,746 | 516 | 5,927 | 5,904 | 5,904 | 5,304 | 0 |
| check-visitors | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-campaign | count-tags | 1 | 2,683 | 0 | 1,797 | 1,797 | 1,797 | 878 | 8 |
| check-campaign | count-tags | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| check-campaign | count-tags | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

[Per-worker data](alternate47-banks.csv) · [Query and program checksums](alternate47-banks.err)
