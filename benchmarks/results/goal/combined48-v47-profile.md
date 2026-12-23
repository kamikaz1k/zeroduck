## Sampled CPU locations in v47

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 2,677 | Pair reduction 24.4%, Measure loop 18.5%, Partition log 18.4%, IDs 10.0% | 11130 (15.2%), 11184 (9.1%), 11426 (7.1%), 11414 (4.7%), 11190 (3.0%) |
| report-Q11-100 | 625 | IDs 37.4%, Snappy 20.6%, Measure loop 19.0%, Other 10.7% | 11430 (5.6%), 12109 (5.3%), 797 (4.0%), 11414 (3.8%), 1658 (3.7%) |
| report-Q14-100 | 6,428 | Snappy 23.6%, Byte lookup 19.5%, Reserve and copy 11.2%, Pair reduction 9.2% | 5671 (8.2%), 5409 (3.7%), 5429 (3.7%), 11130 (3.1%), 5422 (3.0%) |
| report-Q15-100 | 5,457 | Snappy 20.7%, Byte lookup 20.4%, Reserve and copy 9.4%, Inline pair 6.9% | 5671 (6.2%), 11255 (4.3%), 5422 (4.1%), 5409 (3.8%), 5429 (3.7%) |
| phrases100 | 3,568 | Byte lookup 29.9%, Snappy 27.4%, Reserve and copy 14.8%, Byte hash 8.8% | 5671 (9.2%), 5429 (6.7%), 5409 (5.5%), 5422 (5.0%), 1306 (3.5%) |
| top100 | 3,616 | Byte lookup 27.1%, Snappy 25.2%, Reserve and copy 14.8%, Byte hash 9.8% | 5671 (9.4%), 5409 (6.0%), 5429 (5.1%), 5422 (4.9%), 9740 (3.0%) |
| check-pages | 864 | Snappy 27.3%, Reserve and copy 24.3%, Byte hash 13.9%, Byte spans 5.0% | 5671 (17.4%), 10127 (6.7%), 5984 (4.1%), 8677 (3.5%), 5402 (3.4%) |
| check-titles | 1,008 | Snappy 36.2%, Byte hash 16.8%, Byte lookup 16.2%, Reserve and copy 15.4% | 5671 (11.5%), 5402 (6.7%), 9740 (5.1%), 8677 (4.3%), 10127 (4.3%) |
| check-original | 681 | Snappy 36.4%, Reserve and copy 32.6%, Byte hash 16.7%, Byte lookup 5.1% | 5671 (26.9%), 10127 (7.9%), 8677 (5.1%), 9740 (5.0%), 9750 (4.3%) |
| check-visitors | 1,589 | Snappy 23.6%, Byte lookup 15.2%, Byte hash 12.9%, Pair reduction 9.7% | 5671 (6.2%), 11130 (5.2%), 5402 (4.5%), 10127 (3.5%), 8677 (3.1%) |
| check-minor | 293 | Pair counts 34.1%, Inline pair 20.5%, Pair lookup 14.7%, IDs 8.9% | 7835 (14.0%), 11249 (8.2%), 11295 (7.5%), 11257 (5.8%), 11302 (5.8%) |

[Raw samples](combined48-v47-profile.csv) · [Checksums](combined48-v47-profile.log)
