# Persistent VM measurements

764 measured query results and 160 warmups passed output comparisons. All tables use medians after dropping round zero of each block. Times are in milliseconds unless labeled otherwise. A dash indicates an unmeasured combination. Control files are Docker.

## Query wall time

| Treatment / case | Threads | Docker ZeroLang | Docker DuckDB | Apple ZeroLang | Apple DuckDB |
|---|---:|---:|---:|---:|---:|
| original / original37 | 8 | – | – | 121.06 | 59.54 |
| original / original38 | 8 | – | – | 55.98 | 34.96 |
| mounted / original37 | 8 | 114.49 | 111.56 | 102.27 | 75.50 |
| mounted / original38 | 8 | 57.58 | 58.30 | 54.67 | 46.35 |
| default / Q37 | 8 | 113.38 | 82.71 | 100.28 | 49.45 |
| default / Q38 | 8 | 60.03 | 41.38 | 53.18 | 31.38 |
| default / raw | 8 | 18.43 | 126.22 | 12.75 | 62.00 |
| default / taxi | 1 | 226.18 | 256.90 | 141.45 | 147.01 |
| default / taxi | 8 | 41.70 | 45.30 | 24.57 | 27.13 |
| default / title | 8 | 59.47 | 92.22 | 64.10 | 49.55 |
| default / url | 1 | 205.47 | 325.20 | 200.99 | 119.64 |
| default / url | 8 | 41.44 | 67.81 | 30.75 | 29.91 |
| ram / taxi | 1 | – | 76.15 | – | 63.27 |
| ram / taxi | 8 | – | 13.57 | – | 8.78 |
| ram / url | 1 | – | 25.55 | – | 24.77 |
| ram / url | 8 | – | 5.72 | – | 8.20 |
| ram / url-group | 8 | – | 149.68 | – | 76.30 |
| codecs / raw | 1 | – | 137.59 | – | 69.02 |
| codecs / title | 1 | – | 458.82 | – | 177.43 |
| codecs / title-group | 8 | – | 143.91 | – | 84.98 |
| codecs / url | 1 | – | 299.13 | – | 122.62 |
| codecs / url-group | 8 | – | 121.61 | – | 81.14 |
| small / Q37 | 8 | – | 75.13 | – | – |
| small / Q38 | 8 | – | 41.99 | – | – |
| small / raw | 8 | – | 99.52 | – | – |
| small / taxi | 1 | – | 251.81 | – | – |
| small / taxi | 8 | – | 44.20 | – | – |
| small / title | 8 | – | 87.90 | – | – |
| small / url | 1 | – | 303.89 | – | – |
| small / url | 8 | – | 58.29 | – | – |
| pinned / url | 1 | – | 333.54 | – | 158.87 |
| thunderxt88 / Q37 | 8 | – | 75.17 | – | 45.05 |
| thunderxt88 / raw | 1 | – | 99.50 | – | 62.90 |
| thunderxt88 / title | 1 | – | 434.53 | – | 175.19 |
| thunderxt88 / url | 1 | – | 284.10 | – | 124.18 |
| thunderxt88 / url | 8 | – | 50.70 | – | 27.27 |
| thunderx2t99 / Q37 | 8 | – | 78.31 | – | 57.10 |
| thunderx2t99 / raw | 1 | – | 144.34 | – | 88.37 |
| thunderx2t99 / title | 1 | – | 445.73 | – | 193.42 |
| thunderx2t99 / url | 1 | – | 298.50 | – | 118.96 |
| thunderx2t99 / url | 8 | – | 74.13 | – | 46.17 |

## DuckDB counters on guest-local files

| Guest / query | Threads | User ms | Kernel ms | Minor faults | Major faults | Storage bytes | Read chars | Quota throttle µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| apple / Q37 | 8 | 138.89 | 30.18 | 14,520 | 0 | 0 | 53,705,817 | 0 |
| control / Q37 | 8 | 219.80 | 40.60 | 15,710 | 0 | 0 | 53,705,817 | 0 |
| apple / Q38 | 8 | 89.67 | 15.24 | 6,342 | 0 | 0 | 24,408,673 | 0 |
| control / Q38 | 8 | 111.22 | 17.06 | 5,453 | 0 | 0 | 24,408,673 | 0 |
| apple / raw | 8 | 78.54 | 212.71 | 18,191 | 0 | 0 | 384,999,852 | 0 |
| control / raw | 8 | 182.53 | 347.13 | 17,181 | 0 | 0 | 384,999,852 | 0 |
| apple / taxi | 1 | 151.67 | 14.75 | 782 | 0 | 0 | 97,581,216 | 0 |
| control / taxi | 1 | 264.18 | 25.69 | 1,040 | 0 | 0 | 97,581,216 | 0 |
| apple / taxi | 8 | 170.97 | 27.33 | 884 | 0 | 0 | 97,581,216 | 0 |
| control / taxi | 8 | 287.14 | 34.84 | 1,546 | 0 | 0 | 97,581,216 | 0 |
| apple / title | 8 | 239.27 | 86.52 | 9,410 | 0 | 0 | 161,791,497 | 0 |
| control / title | 8 | 518.30 | 72.20 | 11,030 | 0 | 0 | 161,791,497 | 0 |
| apple / url | 1 | 121.48 | 50.19 | 5,510 | 0 | 0 | 132,848,573 | 0 |
| control / url | 1 | 326.63 | 58.00 | 5,098 | 0 | 0 | 132,848,573 | 0 |
| apple / url | 8 | 131.72 | 52.67 | 6,546 | 0 | 0 | 132,848,573 | 0 |
| control / url | 8 | 399.80 | 87.69 | 9,016 | 0 | 0 | 132,848,573 | 0 |
| apple / original37 | 8 | 195.68 | 47.08 | 19,625 | 0 | 0 | 66,757,839 | 0 |
| apple / original38 | 8 | 120.76 | 30.36 | 7,636 | 0 | 0 | 37,588,825 | 0 |

## Standalone Snappy replay

| Shape | Pages | Docker stock | Docker split | Apple stock | Apple split | Gap closed |
|---|---:|---:|---:|---:|---:|---:|
| URL | 354 | 216.96 | 80.26 | 77.33 | 74.32 | 95.7% |
| Title | 462 | 374.27 | 121.83 | 117.97 | 118.12 | 98.6% |
| many | 224 | 62.50 | 20.08 | 20.50 | 19.81 | 99.4% |
| spread | 224 | 34.48 | 11.45 | 11.52 | 11.22 | 99.0% |

Gap closed measures the reduction of the Docker minus Apple time difference within this replay only.

## Pinned ARM64 load loops

| Instruction | Docker | Apple | Docker / Apple |
|---|---:|---:|---:|
| q | 0.92 | 0.89 | 1.04 |
| pairQ | 19.04 | 0.89 | 21.41 |
| x | 0.91 | 0.89 | 1.03 |
| pairX | 0.52 | 0.51 | 1.03 |
| w | 0.92 | 0.89 | 1.03 |
| d | 0.92 | 0.89 | 1.03 |

## System controls

| Test / workers | Unit | Docker | Apple |
|---|---:|---:|---:|
| cpu / atomic-private / 8 | ms | 12.62 | 3.53 |
| cpu / atomic-shared / 8 | ms | 367.22 | 214.06 |
| cpu / cpu / 1 | ms | 62.61 | 62.41 |
| cpu / cpu / 4 | ms | 64.15 | 63.36 |
| cpu / cpu / 8 | ms | 73.20 | 67.85 |
| cpu / cpu / 16 | ms | 154.28 | 144.31 |
| cpu / cpu-pinned / 8 | ms | 73.79 | 68.45 |
| memory / copy / 1 | GB/s | 4.83 | 28.97 |
| memory / dependent16K / 1 | ns/load | 1.29 | 1.32 |
| memory / dependent64M / 1 | ns/load | 126.30 | 147.93 |
| memory / discard-refault / 1 | ms | 85.64 | 73.88 |
| memory / map-touch-unmap / 1 | ms | 75.79 | 140.10 |
| memory / reuse / 1 | ms | 21.05 | 25.47 |
| local / mmap / 1 | ms | 4.32 | 2.69 |
| local / pread16K / 1 | ms | 17.25 | 8.54 |
| local / pread1M / 1 | ms | 19.23 | 8.75 |
| host / mmap / 1 | ms | 3.60 | 2.71 |
| host / pread16K / 1 | ms | 17.68 | 6.06 |
| host / pread1M / 1 | ms | 17.52 | 6.00 |

## Copy rates by libc setting

| Setting | Working set KiB | Docker GB/s | Apple GB/s |
|---|---:|---:|---:|
| default | 16 | 4.94 | 73.20 |
| default | 131072 | 4.95 | 30.73 |
| thunderxt88 | 16 | 76.92 | 78.01 |
| thunderxt88 | 131072 | 25.02 | 29.81 |
| thunderx2t99 | 16 | 5.46 | 73.80 |
| thunderx2t99 | 131072 | 5.20 | 32.80 |
