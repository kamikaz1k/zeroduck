## Sampled CPU locations in v40

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-8 | 418 | Pair insert 34.2%, Pair lookup 28.0%, Measure loop 15.8%, Other 10.8% | 6018 (22.2%), 5984 (15.6%), 5986 (8.1%), 6014 (5.7%), 5888 (4.5%) |
| report-Q11-8 | 126 | Pair insert 36.5%, Pair lookup 19.0%, Measure loop 13.5%, Group offsets 10.3% | 6018 (31.0%), 5984 (19.0%), 2061 (5.6%), 2070 (5.6%), 797 (3.2%) |
| report-Q14-8 | 421 | Pair insert 17.8%, Pair lookup 13.3%, Reserve and copy 11.2%, Measure loop 10.7% | 6018 (14.7%), 5671 (7.8%), 5984 (7.8%), 5986 (3.6%), 2088 (3.1%) |
| report-Q15-8 | 441 | Pair insert 18.8%, Pair lookup 13.8%, Snappy 11.3%, Byte lookup 11.3% | 6018 (12.5%), 5984 (6.8%), 5450 (5.4%), 5671 (5.2%), 5986 (4.5%) |
| report-Q9-100 | 5,490 | Pair insert 43.2%, Pair lookup 33.7%, Measure loop 9.5%, Other 6.7% | 5997 (28.1%), 5986 (11.1%), 6018 (10.0%), 5906 (7.5%), 5984 (4.8%) |
| report-Q11-100 | 1,142 | Measure loop 23.8%, IDs 18.7%, Pair counts 17.4%, Group offsets 13.5% | 6130 (12.2%), 2070 (10.0%), 797 (5.7%), 2061 (5.6%), 2088 (5.6%) |
| report-Q14-100 | 6,794 | Pair insert 24.0%, Byte lookup 20.7%, Pair lookup 15.6%, Snappy 8.3% | 5997 (10.8%), 6018 (9.9%), 5986 (7.4%), 5429 (5.2%), 5984 (4.7%) |
| report-Q15-100 | 6,149 | Pair lookup 27.5%, Byte lookup 19.9%, Pair insert 14.8%, Snappy 9.1% | 5995 (9.4%), 6018 (8.7%), 5989 (5.9%), 5429 (5.0%), 5984 (4.3%) |

[Raw samples](pairs-profile.csv) · [Checksums](pairs-profile.log)
