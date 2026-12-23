## Sampled CPU locations in direct-index-next

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 3,157 | Partition log 25.7%, Measure loop 18.2%, Pair reduction 16.2%, Integer grouping 10.8% | 11130 (22.7%), 11426 (6.9%), 11184 (5.2%), 11414 (4.1%), 12042 (2.9%) |
| report-Q11-100 | 574 | IDs 34.8%, Snappy 21.8%, Measure loop 18.5%, Group offsets 9.6% | 12109 (6.3%), 797 (5.2%), 11430 (4.7%), 1658 (4.2%), 11130 (3.5%) |
| report-Q14-100 | 4,480 | Snappy 23.9%, Byte lookup 16.1%, Reserve and copy 11.8%, Pair reduction 8.8% | 5671 (7.4%), 5422 (4.2%), 1306 (2.6%), 11130 (2.4%), 5402 (2.2%) |
| report-Q15-100 | 6,574 | Snappy 24.4%, Byte lookup 15.1%, Reserve and copy 14.1%, Inline pair 7.2% | 5671 (10.6%), 11255 (4.4%), 5422 (3.2%), 8707 (2.6%), 5450 (2.6%) |
| phrases100 | 3,146 | Snappy 29.4%, Byte lookup 22.0%, Reserve and copy 16.7%, Byte hash 10.2% | 5671 (10.4%), 5422 (5.5%), 1306 (3.7%), 9740 (3.3%), 5402 (3.1%) |
| top100 | 3,170 | Snappy 29.0%, Byte lookup 20.9%, Reserve and copy 16.1%, Byte hash 9.7% | 5671 (9.9%), 5422 (5.6%), 1306 (3.7%), 5402 (3.1%), 8677 (2.8%) |
| check-pages | 1,081 | Reserve and copy 28.5%, Snappy 27.5%, Byte hash 14.8%, Inline pair 4.3% | 5671 (23.6%), 10127 (6.1%), 8677 (3.7%), 5402 (3.3%), 9740 (3.0%) |
| check-titles | 1,161 | Snappy 35.5%, Byte hash 16.0%, Byte lookup 15.5%, Reserve and copy 15.0% | 5671 (10.9%), 5402 (5.9%), 8677 (5.4%), 9750 (4.7%), 9740 (4.2%) |
| check-original | 678 | Snappy 34.2%, Reserve and copy 30.5%, Byte hash 19.2%, Byte lookup 7.1% | 5671 (24.2%), 10127 (9.1%), 9740 (4.0%), 8696 (3.7%), 8677 (3.4%) |
| check-visitors | 1,239 | Snappy 27.5%, Byte lookup 13.1%, Byte hash 12.9%, Reserve and copy 12.2% | 5671 (6.6%), 5402 (4.8%), 8677 (4.2%), 11130 (4.1%), 10127 (3.8%) |
| check-minor | 229 | Pair counts 40.6%, Measure loop 13.1%, Pair lookup 10.9%, IDs 8.7% | 7835 (17.0%), 11295 (7.9%), 12082 (6.6%), 12087 (6.1%), 11302 (5.2%) |

[Raw samples](combined48-direct-index-next-profile.csv) · [Checksums](combined48-direct-index-next-profile.log)
