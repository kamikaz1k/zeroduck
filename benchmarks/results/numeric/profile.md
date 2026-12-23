## Worker CPU samples

| Area | Samples | Share |
|---|---:|---:|
| Byte probe and equality | 6,473 | 26.2% |
| Pair allocation and publication | 4,114 | 16.6% |
| Pair hash, probe and equality | 3,004 | 12.1% |
| Snappy | 2,711 | 11.0% |
| Other worker instructions | 2,588 | 10.5% |
| Byte allocation, copy and publication | 2,504 | 10.1% |
| Shared distinct increments | 1,664 | 6.7% |
| Presence and reference writes | 1,008 | 4.1% |
| Byte hash | 679 | 2.7% |
| Total | 24,745 | 100% |

## Q14 cgroup measurements after warmup

| Engine | Median ms | Range ms | Median faults | Median major faults | File refaults | Memory stall µs |
|---|---:|---:|---:|---:|---:|---:|
| v26 | 3163 | 1775–4295 | 2,078,542 | 883 | 0 | 0 |
| duck | 2633 | 1853–3881 | 708,710 | 289 | 0 | 0 |
