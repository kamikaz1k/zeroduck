## Sampled CPU locations in direct-index

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 3,198 | Partition log 22.7%, Measure loop 18.6%, Pair reduction 15.4%, Integer grouping 12.4% | 11130 (19.2%), 11426 (6.5%), 11184 (4.7%), 11414 (4.6%), 12042 (2.8%) |
| report-Q11-100 | 624 | IDs 35.9%, Snappy 22.6%, Measure loop 15.1%, Other 11.2% | 12109 (5.9%), 4539 (4.8%), 11130 (4.5%), 797 (4.0%), 1658 (3.8%) |
| report-Q14-100 | 4,979 | Snappy 22.2%, Byte lookup 22.1%, Reserve and copy 11.3%, Pair reduction 9.6% | 5671 (6.9%), 5429 (4.6%), 5409 (4.2%), 5422 (3.7%), 8677 (2.3%) |
| report-Q15-100 | 5,006 | Byte lookup 21.0%, Snappy 20.6%, Reserve and copy 11.0%, Inline pair 7.3% | 5671 (7.1%), 11255 (4.6%), 5429 (4.0%), 5409 (4.0%), 5422 (3.5%) |
| phrases100 | 3,015 | Snappy 28.6%, Byte lookup 28.4%, Reserve and copy 15.5%, Byte hash 8.6% | 5671 (9.5%), 5409 (5.9%), 5429 (5.8%), 5422 (5.1%), 8677 (3.6%) |
| top100 | 3,296 | Byte lookup 27.9%, Snappy 25.7%, Reserve and copy 13.6%, Byte hash 9.0% | 5671 (7.7%), 5429 (6.4%), 5409 (5.4%), 5422 (4.3%), 1306 (3.2%) |
| check-pages | 864 | Snappy 28.6%, Reserve and copy 24.9%, Byte hash 15.0%, Byte lookup 4.7% | 5671 (18.6%), 10127 (7.8%), 8677 (4.2%), 5402 (3.7%), 8696 (3.6%) |
| check-titles | 919 | Snappy 40.0%, Byte hash 16.9%, Byte lookup 14.3%, Reserve and copy 12.8% | 5671 (8.5%), 5402 (7.3%), 8677 (6.1%), 9740 (5.7%), 8696 (4.5%) |
| check-original | 708 | Snappy 34.6%, Reserve and copy 30.4%, Byte hash 19.8%, Byte lookup 8.1% | 5671 (22.7%), 10127 (8.8%), 5402 (5.6%), 9740 (4.0%), 1306 (3.8%) |
| check-visitors | 1,339 | Snappy 28.3%, Byte hash 13.6%, Byte lookup 12.2%, Reserve and copy 11.7% | 5671 (7.5%), 5402 (4.8%), 9740 (4.5%), 10127 (3.7%), 11130 (3.7%) |
| check-minor | 249 | Pair counts 32.1%, Inline pair 21.3%, Pair lookup 12.0%, Measure loop 9.6% | 7835 (17.7%), 11249 (9.6%), 5975 (6.8%), 11295 (5.6%), 12082 (5.2%) |

[Raw samples](combined48-direct-index-profile.csv) · [Checksums](combined48-direct-index-profile.log)
