## Sampled CPU locations in pair-radix

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| pairs-runs | 137 | Pair counts 83.2%, Measure loop 7.3%, Pair reduction 4.4%, Other 2.9% | 11194 (62.8%), 11191 (19.7%), 11182 (2.2%), 2067 (1.5%), 2071 (1.5%) |
| pairs-shuffled | 407 | Partition log 51.4%, Pair counts 28.3%, Pair reduction 9.1%, Measure loop 6.1% | 11130 (48.6%), 11194 (19.2%), 11191 (9.1%), 11184 (2.9%), 5891 (1.7%) |
| report-Q9-8 | 378 | Pair counts 35.7%, Other 19.0%, Measure loop 12.7%, IDs 10.8% | 11191 (21.2%), 11194 (14.6%), 11130 (5.3%), 2011 (4.2%), 4686 (4.0%) |
| report-Q11-8 | 70 | IDs 37.1%, Group offsets 25.7%, Measure loop 18.6%, Snappy 12.9% | 6113 (8.6%), 2070 (7.1%), 6112 (7.1%), 2088 (5.7%), 804 (4.3%) |
| report-Q14-8 | 714 | Byte lookup 29.8%, Snappy 14.7%, Reserve and copy 10.6%, Publish 9.0% | 5407 (17.4%), 5450 (8.1%), 5671 (7.1%), 5409 (6.0%), 5429 (4.5%) |
| report-Q9-100 | 6,850 | Pair counts 41.8%, Other 13.0%, Measure loop 12.1%, Pair reduction 10.8% | 11191 (24.7%), 11194 (17.1%), 11130 (7.1%), 4686 (3.8%), 11184 (3.2%) |
| report-Q11-100 | 1,213 | IDs 21.7%, Group offsets 20.7%, Measure loop 19.1%, Pair counts 17.6% | 11194 (15.1%), 6113 (7.8%), 2070 (6.4%), 2088 (5.9%), 6098 (4.9%) |
| report-Q14-100 | 10,090 | Byte lookup 30.5%, Reserve and copy 13.8%, Snappy 13.5%, Group offsets 8.4% | 5671 (12.4%), 5429 (7.1%), 5412 (5.1%), 5409 (4.7%), 5422 (4.4%) |

[Raw samples](pairs-radix-profile.csv) · [Checksums](pairs-radix-profile.log)
