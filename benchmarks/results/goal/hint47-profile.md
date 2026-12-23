## Sampled CPU locations in log-hint64

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 2,089 | Pair reduction 29.1%, Measure loop 16.9%, IDs 9.9%, Prepare pages 9.3% | 11184 (10.4%), 12090 (9.2%), 11426 (6.9%), 11195 (3.4%), 11414 (3.4%) |
| report-Q11-100 | 646 | IDs 31.1%, Snappy 21.1%, Group offsets 16.3%, Measure loop 14.6% | 11430 (4.5%), 6098 (4.3%), 1656 (4.2%), 4537 (3.6%), 4539 (3.6%) |
| report-Q14-100 | 3,641 | Snappy 21.9%, Byte lookup 18.7%, Group offsets 9.3%, Reserve and copy 8.5% | 5671 (5.2%), 5429 (4.1%), 5422 (3.9%), 5409 (3.8%), 6112 (3.0%) |
| report-Q9-8 | 120 | Integer grouping 21.7%, Measure loop 20.8%, Counter mapping 15.0%, IDs 13.3% | 11426 (10.8%), 12042 (8.3%), 12090 (8.3%), 12009 (5.0%), 11069 (4.2%) |
| pairs-taxi | 1,189 | Prepare pages 23.3%, Partition log 21.9%, Pair lookup 13.2%, Measure loop 8.1% | 12090 (23.2%), 11107 (8.4%), 5997 (6.0%), 11069 (4.2%), 11130 (3.7%) |
| pairs-quantity | 5,283 | Pair lookup 43.0%, Pair counts 16.0%, Partition log 11.5%, Snappy 7.7% | 5995 (20.1%), 7825 (8.7%), 5987 (6.5%), 11145 (6.5%), 6180 (5.0%) |
| pairs-engine | 176 | Prepare pages 25.6%, Measure loop 15.3%, IDs 13.1%, Snappy 9.1% | 12090 (25.6%), 11069 (5.1%), 4537 (4.5%), 11426 (4.5%), 11414 (4.0%) |
| pairs-counter | 57 | Measure loop 43.9%, IDs 12.3%, Integer grouping 10.5%, Snappy 8.8% | 11426 (15.8%), 11422 (8.8%), 12090 (8.8%), 11418 (7.0%), 12009 (5.3%) |
| pairs-shuffled | 236 | Prepare pages 33.5%, Measure loop 19.1%, Pair reduction 16.9%, Integer grouping 9.3% | 12090 (33.5%), 11107 (4.2%), 5894 (3.8%), 5891 (3.4%), 11184 (3.4%) |
| distinct-wide | 27 | Counter mapping 14.8%, Pair reduction 14.8%, Prepare pages 14.8%, Other 11.1% | 11069 (14.8%), 12090 (14.8%), 7431 (7.4%), 11191 (7.4%), 1648 (3.7%) |
| distinct-hot | 20 | Pair hash 20.0%, Snappy 20.0%, Other 15.0%, Measure loop 15.0% | 9799 (15.0%), 6118 (10.0%), 11107 (10.0%), 11413 (10.0%), 12090 (10.0%) |

[Raw samples](hint47-profile.csv) · [Checksums](hint47-profile.log)
