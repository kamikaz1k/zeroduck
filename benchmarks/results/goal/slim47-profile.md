## Sampled CPU locations in log-tight

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 2,244 | Pair reduction 26.5%, Measure loop 20.5%, Partition log 13.8%, IDs 10.6% | 11117 (10.4%), 11184 (9.6%), 11426 (7.8%), 11414 (5.0%), 11190 (3.2%) |
| report-Q11-100 | 496 | IDs 32.5%, Snappy 23.4%, Group offsets 18.5%, Measure loop 14.7% | 1658 (5.0%), 6098 (5.0%), 4542 (3.4%), 11414 (3.4%), 11445 (3.2%) |
| report-Q14-100 | 4,549 | Byte lookup 19.7%, Snappy 19.7%, Pair reduction 10.1%, Group offsets 9.7% | 5671 (5.3%), 5429 (4.2%), 5422 (4.1%), 5409 (3.8%), 6112 (2.9%) |
| report-Q9-8 | 109 | Measure loop 35.8%, Integer grouping 14.7%, IDs 13.8%, Partition log 11.9% | 11426 (16.5%), 11422 (8.3%), 11117 (7.3%), 12042 (7.3%), 11418 (5.5%) |
| pairs-taxi | 1,424 | Partition log 40.3%, Pair lookup 14.7%, Measure loop 10.1%, Pair insert 6.5% | 11117 (20.6%), 11107 (8.3%), 5997 (5.0%), 12083 (4.0%), 11115 (3.3%) |
| pairs-quantity | 7,314 | Pair lookup 35.6%, Partition log 16.6%, Counter mapping 14.0%, Measure loop 8.4% | 5995 (17.7%), 11102 (7.8%), 11105 (7.2%), 11145 (6.9%), 5987 (6.2%) |
| pairs-engine | 73 | Partition log 27.4%, IDs 20.5%, Measure loop 20.5%, Counter mapping 9.6% | 11117 (23.3%), 11414 (9.6%), 11069 (5.5%), 11426 (5.5%), 4470 (4.1%) |
| pairs-counter | 46 | Measure loop 45.7%, IDs 15.2%, Partition log 13.0%, Pair hash 8.7% | 11426 (15.2%), 11117 (13.0%), 11414 (13.0%), 11418 (13.0%), 4537 (4.3%) |
| pairs-shuffled | 85 | Partition log 51.8%, Measure loop 18.8%, Integer grouping 11.8%, Other 7.1% | 11117 (34.1%), 11107 (12.9%), 4686 (7.1%), 5891 (5.9%), 1397 (4.7%) |
| distinct-wide | 53 | Partition log 26.4%, Measure loop 20.8%, Pair counts 13.2%, Other 9.4% | 11117 (22.6%), 2061 (13.2%), 11191 (7.5%), 1648 (5.7%), 11194 (5.7%) |
| distinct-hot | 24 | Measure loop 33.3%, Other 12.5%, Byte batch 12.5%, Snappy 8.3% | 2067 (12.5%), 6113 (8.3%), 1088 (4.2%), 1257 (4.2%), 1648 (4.2%) |

[Raw samples](slim47-profile.csv) · [Checksums](slim47-profile.log)
