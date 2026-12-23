# Four-way runtime measurements

Validated 960 timed results including 192 warmups, plus 72 memory checks. Times in milliseconds.

## Warm medians

Each cell shows ZeroLang / DuckDB. All cases use eight workers unless marked serial.

| Query | Docker host | Apple host | Docker local | Apple local |
|---|---:|---:|---:|---:|
| URL plain count | 153.83 / 191.06 | 127.04 / 182.48 | 13.05 / 55.08 | 11.99 / 54.00 |
| URL Snappy count | 64.88 / 85.16 | 65.23 / 68.21 | 33.99 / 52.40 | 29.86 / 25.70 |
| Title Snappy count | 83.22 / 119.56 | 81.83 / 72.12 | 53.16 / 89.07 | 55.08 / 42.97 |
| Taxi filtered aggregate | 60.15 / 85.33 | 42.49 / 42.65 | 40.13 / 40.88 | 26.74 / 34.48 |
| URL Snappy top 1 | 289.83 / 180.54 | 199.61 / 110.26 | 197.78 / 120.07 | 184.86 / 103.57 |
| Title Snappy top 1 | 255.98 / 198.25 | 170.12 / 119.63 | 259.36 / 161.23 | 168.88 / 96.79 |
| Q37 projected | 108.23 / 96.45 | 103.84 / 71.79 | 113.41 / 82.75 | 101.31 / 53.52 |
| Q38 projected | 56.12 / 51.33 | 55.69 / 40.66 | 52.94 / 42.53 | 50.00 / 28.68 |
| URL plain count serial | 229.86 / 206.10 | 201.64 / 214.20 | 70.09 / 153.60 | 65.55 / 79.46 |
| URL Snappy count serial | 233.03 / 317.45 | 232.55 / 149.43 | 203.48 / 292.97 | 201.23 / 121.78 |
| Taxi filtered aggregate serial | 252.84 / 256.64 | 177.01 / 169.10 | 223.20 / 258.35 | 146.02 / 146.73 |
| Q37 original | 117.10 / 104.32 | 102.09 / 75.44 | — | — |
| Q38 original | 70.63 / 67.64 | 57.75 / 51.70 | — | — |

## Relative performance and timing spread

Geometric means weight the eight shared parallel cases equally. Ratios above one favor the second option. The last two columns give the median relative median absolute deviation across those cases.

| Configuration | DuckDB / ZeroLang | ZeroLang MAD | DuckDB MAD |
|---|---:|---:|---:|
| Docker host | 1.034× | 7.6% | 5.1% |
| Apple host | 0.845× | 5.6% | 6.0% |
| Docker local | 1.119× | 8.9% | 3.5% |
| Apple local | 0.886× | 6.3% | 8.7% |

| Comparison | Engine | First block | Second block | Pooled medians | Cases faster for second |
|---|---:|---:|---:|---:|---:|
| Docker host / Apple host | zero | 1.216× | 1.181× | 1.188× | 7 |
| Docker host / Apple host | duck | 1.482× | 1.498× | 1.454× | 8 |
| Docker local / Apple local | zero | 1.186× | 1.091× | 1.169× | 7 |
| Docker local / Apple local | duck | 1.752× | 1.432× | 1.477× | 8 |
| Docker host / Docker local | zero | 1.616× | 1.852× | 1.722× | 6 |
| Docker host / Docker local | duck | 1.337× | 1.650× | 1.591× | 8 |
| Apple host / Apple local | zero | 1.576× | 1.711× | 1.694× | 8 |
| Apple host / Apple local | duck | 1.581× | 1.577× | 1.616× | 8 |

## Scaling from one to eight workers

| Query | Engine | Docker host | Apple host | Docker local | Apple local |
|---|---:|---:|---:|---:|---:|
| URL plain count | zero | 1.49× | 1.59× | 5.37× | 5.47× |
| URL plain count | duck | 1.08× | 1.17× | 2.79× | 1.47× |
| URL Snappy count | zero | 3.59× | 3.57× | 5.99× | 6.74× |
| URL Snappy count | duck | 3.73× | 2.19× | 5.59× | 4.74× |
| Taxi filtered aggregate | zero | 4.20× | 4.17× | 5.56× | 5.46× |
| Taxi filtered aggregate | duck | 3.01× | 3.96× | 6.32× | 4.26× |

## Parallel throughput in million input rows per second

Values use total logical rows before filtering and pruning. Each cell shows ZeroLang / DuckDB.

| Query | Docker host | Apple host | Docker local | Apple local |
|---|---:|---:|---:|---:|
| URL plain count | 26.0 / 20.9 | 31.5 / 21.9 | 306.5 / 72.6 | 333.6 / 74.1 |
| URL Snappy count | 61.6 / 47.0 | 61.3 / 58.6 | 117.7 / 76.3 | 134.0 / 155.7 |
| Title Snappy count | 48.1 / 33.5 | 48.9 / 55.5 | 75.2 / 44.9 | 72.6 / 93.1 |
| Taxi filtered aggregate | 684.4 / 482.5 | 968.9 / 965.3 | 1025.8 / 1007.2 | 1539.7 / 1194.1 |
| URL Snappy top 1 | 13.8 / 22.2 | 20.0 / 36.3 | 20.2 / 33.3 | 21.6 / 38.6 |
| Title Snappy top 1 | 15.6 / 20.2 | 23.5 / 33.4 | 15.4 / 24.8 | 23.7 / 41.3 |
| Q37 projected | 923.9 / 1036.8 | 963.0 / 1393.0 | 881.7 / 1208.4 | 987.1 / 1868.4 |
| Q38 projected | 1782.0 / 1948.1 | 1795.7 / 2459.1 | 1888.8 / 2351.4 | 2000.0 / 3487.2 |

## Sampled peak process-tree PSS in MiB

Each cell shows ZeroLang / DuckDB in a separate untimed run. Excludes the VM and unowned page cache.

| Query | Docker host | Apple host | Docker local | Apple local |
|---|---:|---:|---:|---:|
| URL plain count | 65.9 / 416.2 | 59.4 / 417.4 | 17.1 / 425.6 | 20.7 / 402.1 |
| URL Snappy count | 28.3 / 195.3 | 31.6 / 191.2 | 33.8 / 195.9 | 40.8 / 200.1 |
| Title Snappy count | 38.1 / 221.9 | 42.0 / 218.7 | 48.8 / 226.9 | 57.4 / 226.7 |
| Taxi filtered aggregate | 53.5 / 93.5 | 51.0 / 93.7 | 55.1 / 97.4 | 39.8 / 97.2 |
| URL Snappy top 1 | 296.3 / 509.5 | 291.4 / 515.6 | 290.2 / 515.2 | 294.9 / 499.7 |
| Title Snappy top 1 | 196.6 / 470.0 | 176.3 / 477.3 | 228.9 / 497.4 | 201.4 / 469.9 |
| Q37 projected | 101.6 / 201.3 | 102.5 / 191.2 | 98.3 / 197.7 | 102.0 / 191.8 |
| Q38 projected | 55.6 / 87.6 | 56.6 / 91.1 | 56.7 / 87.8 | 57.5 / 93.0 |

## Relative median absolute deviation by query

| Query | Engine | Docker host | Apple host | Docker local | Apple local |
|---|---:|---:|---:|---:|---:|
| URL plain count | zero | 7.6% | 1.1% | 12.6% | 6.1% |
| URL plain count | duck | 5.9% | 19.2% | 19.6% | 24.8% |
| URL Snappy count | zero | 8.8% | 11.4% | 9.5% | 2.1% |
| URL Snappy count | duck | 4.3% | 19.2% | 2.2% | 4.7% |
| Title Snappy count | zero | 3.0% | 3.2% | 4.6% | 3.8% |
| Title Snappy count | duck | 2.4% | 3.8% | 4.1% | 7.3% |
| Taxi filtered aggregate | zero | 7.6% | 4.4% | 3.0% | 5.7% |
| Taxi filtered aggregate | duck | 24.6% | 6.7% | 1.8% | 15.2% |
| URL Snappy top 1 | zero | 20.0% | 10.9% | 17.3% | 18.7% |
| URL Snappy top 1 | duck | 9.4% | 9.4% | 2.9% | 18.7% |
| Title Snappy top 1 | zero | 16.0% | 3.5% | 24.2% | 12.2% |
| Title Snappy top 1 | duck | 7.5% | 2.9% | 12.7% | 10.1% |
| Q37 projected | zero | 1.9% | 6.7% | 8.3% | 12.3% |
| Q37 projected | duck | 1.2% | 5.3% | 6.0% | 6.2% |
| Q38 projected | zero | 2.9% | 6.9% | 5.4% | 6.4% |
| Q38 projected | duck | 3.2% | 1.8% | 2.6% | 4.1% |

## Fresh container for one host-mounted URL count

| CLI | ZeroLang ms | DuckDB ms |
|---|---:|---:|
| docker | 338.8 | 532.3 |
| container | 1290.9 | 1368.6 |
