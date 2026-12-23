## Sampled CPU locations in v46

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 2,506 | Pair reduction 24.5%, Partition log 20.2%, Measure loop 16.8%, Integer grouping 10.6% | 11130 (16.7%), 11184 (8.3%), 11426 (6.1%), 11414 (3.6%), 11169 (3.5%) |
| report-Q11-100 | 422 | IDs 27.7%, Snappy 20.6%, Group offsets 19.2%, Measure loop 14.7% | 6098 (5.7%), 11430 (4.5%), 11445 (4.0%), 4539 (3.8%), 797 (3.6%) |
| report-Q14-100 | 3,656 | Snappy 20.2%, Byte lookup 17.9%, Group offsets 9.9%, Reserve and copy 9.1% | 5671 (5.5%), 5429 (3.8%), 5422 (3.8%), 6112 (3.3%), 5409 (3.2%) |
| report-Q9-8 | 163 | Integer grouping 23.9%, Measure loop 22.1%, IDs 15.3%, Snappy 11.0% | 11130 (8.6%), 12042 (8.6%), 12009 (7.4%), 11426 (6.7%), 11414 (4.9%) |
| pairs-taxi | 1,477 | Partition log 49.5%, Pair lookup 12.3%, Measure loop 7.9%, Pair insert 6.6% | 11130 (31.9%), 11107 (7.5%), 5997 (5.5%), 11069 (3.2%), 11105 (2.9%) |
| pairs-quantity | 5,775 | Pair lookup 36.7%, Partition log 24.2%, Pair counts 15.0%, Snappy 6.9% | 5995 (16.6%), 11130 (12.6%), 7825 (8.0%), 11145 (6.2%), 5987 (5.2%) |
| pairs-engine | 63 | Partition log 28.6%, Measure loop 25.4%, Snappy 17.5%, IDs 12.7% | 11130 (22.2%), 11426 (9.5%), 11422 (6.3%), 11114 (4.8%), 12009 (4.8%) |
| pairs-counter | 57 | Measure loop 36.8%, Partition log 24.6%, IDs 10.5%, Snappy 8.8% | 11130 (17.5%), 11426 (15.8%), 11418 (7.0%), 1657 (5.3%), 11414 (5.3%) |
| pairs-shuffled | 79 | Partition log 49.4%, Measure loop 38.0%, Pair hash 5.1%, Other 3.8% | 11130 (41.8%), 5891 (8.9%), 5894 (5.1%), 2061 (3.8%), 2067 (3.8%) |
| distinct-wide | 84 | Measure loop 16.7%, Other 15.5%, Partition log 13.1%, Counter mapping 9.5% | 11069 (9.5%), 11130 (9.5%), 5976 (4.8%), 7431 (3.6%), 11107 (3.6%) |
| distinct-hot | 41 | Partition log 34.1%, Measure loop 19.5%, Other 12.2%, Pair hash 7.3% | 11130 (34.1%), 6118 (7.3%), 80 (2.4%), 89 (2.4%), 1648 (2.4%) |

[Raw samples](hint47-control-profile.csv) · [Checksums](hint47-control-profile.log)
