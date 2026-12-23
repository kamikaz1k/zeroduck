# Page work contributed by idle workers

Each row shows the median of 4 independent calls. Helpers counts successful helper launches. Active counts those that acquired a page. The last two columns count first occurrences won by helpers and their share of the final exact count. Rows includes nulls and rejected values. A zero share can reflect no launches or a duplicate-heavy input. These instrumented calls only check coverage and answers.

## Files first

| Query | Limit | Helpers | Active | Pages | Rows | First occurrences | Share |
|---|---|---:|---:|---:|---:|---:|---:|
| Distinct original URLs | One | 4 | 4 | 33 | 212,901.5 | 31,601.0 | 3.7% |
| Distinct original URLs | Three | 6.5 | 6.5 | 33 | 250,904.0 | 33,261.0 | 3.9% |
| Distinct original URLs | Earlier | 8.5 | 8 | 37.5 | 248,856.0 | 35,102.0 | 4.1% |
| Distinct titles | One | 4.5 | 4.5 | 19.5 | 188,261.5 | 23,267.0 | 1.9% |
| Distinct titles | Three | 6 | 6 | 20.5 | 184,327.5 | 23,114.5 | 1.9% |
| Distinct titles | Earlier | 7.5 | 7.5 | 22.5 | 214,922.0 | 21,336.0 | 1.8% |
| Distinct campaigns | One | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| Distinct campaigns | Three | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| Distinct campaigns | Earlier | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| phrases8 | One | 1 | 1 | 3 | 105,472.0 | 32,191.5 | 4.4% |
| phrases8 | Three | 2.5 | 2.5 | 4 | 141,824.0 | 38,887.0 | 5.4% |
| phrases8 | Earlier | 4 | 4 | 5.5 | 220,672.0 | 45,111.0 | 6.2% |
| phrases100 | One | 0.5 | 0.5 | 1 | 18,944.0 | 3,340.5 | 0.1% |
| phrases100 | Three | 0.5 | 0.5 | 1 | 71,680.0 | 5,277.0 | 0.1% |
| phrases100 | Earlier | 2.5 | 2.5 | 3 | 214,823.5 | 14,897.5 | 0.2% |
| exact-URL-8 | One | 4 | 4 | 23.5 | 329,522.0 | 95,118.5 | 4.2% |
| exact-URL-8 | Three | 7.5 | 7.5 | 25.5 | 370,162.0 | 110,134.5 | 4.9% |
| exact-URL-8 | Earlier | 10 | 10 | 34.5 | 482,870.0 | 137,142.5 | 6.1% |
| exact-Title-8 | One | 6 | 6 | 41 | 323,855.0 | 79,326.0 | 5.8% |
| exact-Title-8 | Three | 10 | 10 | 54 | 421,085.0 | 112,326.0 | 8.3% |
| exact-Title-8 | Earlier | 10 | 10 | 41 | 326,813.0 | 93,204.0 | 6.9% |
| exact-Referer-8 | One | 4 | 4 | 37 | 472,075.0 | 177,737.5 | 7.6% |
| exact-Referer-8 | Three | 8.5 | 8.5 | 39.5 | 496,946.0 | 178,036.5 | 7.6% |
| exact-Referer-8 | Earlier | 10 | 10 | 41.5 | 498,909.0 | 176,971.5 | 7.5% |
| exact-MobilePhoneModel-8 | One | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| exact-MobilePhoneModel-8 | Three | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| exact-MobilePhoneModel-8 | Earlier | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |

## Row groups first

| Query | Limit | Helpers | Active | Pages | Rows | First occurrences | Share |
|---|---|---:|---:|---:|---:|---:|---:|
| Distinct original URLs | One | 4.5 | 4.5 | 40.5 | 422,031.0 | 61,273.0 | 7.1% |
| Distinct original URLs | Three | 9 | 9 | 44 | 456,091.0 | 62,518.0 | 7.3% |
| Distinct original URLs | Earlier | 10 | 9.5 | 46.5 | 448,923.0 | 67,524.5 | 7.9% |
| Distinct titles | One | 5 | 5 | 47 | 474,183.5 | 63,910.0 | 5.3% |
| Distinct titles | Three | 9 | 9 | 41.5 | 385,112.0 | 46,514.0 | 3.9% |
| Distinct titles | Earlier | 8.5 | 8.5 | 45.5 | 430,896.5 | 52,051.5 | 4.3% |
| Distinct campaigns | One | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| Distinct campaigns | Three | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| Distinct campaigns | Earlier | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| phrases8 | One | 1 | 1 | 1.5 | 55,296.0 | 14,186.5 | 2.0% |
| phrases8 | Three | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| phrases8 | Earlier | 2.5 | 2 | 3 | 184,832.0 | 24,766.5 | 3.4% |
| phrases100 | One | 1 | 1 | 2 | 96,256.0 | 11,779.5 | 0.2% |
| phrases100 | Three | 1 | 1 | 2.5 | 150,528.0 | 14,244.5 | 0.2% |
| phrases100 | Earlier | 4 | 4 | 5.5 | 329,728.0 | 32,984.0 | 0.5% |
| exact-URL-8 | One | 5 | 5 | 41 | 472,576.0 | 78,137.0 | 3.4% |
| exact-URL-8 | Three | 9 | 9 | 54 | 632,722.0 | 101,955.5 | 4.5% |
| exact-URL-8 | Earlier | 11.5 | 11 | 62.5 | 723,403.0 | 114,477.0 | 5.1% |
| exact-Title-8 | One | 5.5 | 5.5 | 69 | 679,321.0 | 75,214.5 | 5.5% |
| exact-Title-8 | Three | 10.5 | 10.5 | 77.5 | 770,912.0 | 83,557.5 | 6.2% |
| exact-Title-8 | Earlier | 8.5 | 8.5 | 67 | 665,369.0 | 73,473.0 | 5.4% |
| exact-Referer-8 | One | 4.5 | 4.5 | 39 | 515,296.0 | 85,997.0 | 3.7% |
| exact-Referer-8 | Three | 8.5 | 8.5 | 49.5 | 654,393.0 | 102,743.5 | 4.4% |
| exact-Referer-8 | Earlier | 9.5 | 9.5 | 41.5 | 549,152.0 | 85,512.0 | 3.6% |
| exact-MobilePhoneModel-8 | One | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| exact-MobilePhoneModel-8 | Three | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |
| exact-MobilePhoneModel-8 | Earlier | 0 | 0 | 0 | 0.0 | 0.0 | 0.0% |

One and Three require at least 1 MiB of compressed input beyond the current page. Earlier allows up to three helpers at 256 KiB. The ordinary reader keeps the entire scalar chunk with its row-group owner.

[Events](lend48-work.csv) · [Answers and checksums](lend48-work.err)
