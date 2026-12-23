## Sampled CPU locations in span-int

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| top100 | 2,634 | Byte lookup 27.9%, Snappy 25.4%, Reserve and copy 15.5%, Byte hash 8.5% | 5671 (10.3%), 5429 (5.7%), 5409 (5.3%), 5422 (4.6%), 8677 (3.0%) |
| report-Q9-100 | 1,760 | Pair reduction 26.8%, Measure loop 17.3%, Partition log 16.7%, Integer grouping 10.6% | 11130 (14.0%), 11184 (11.8%), 11426 (6.8%), 11414 (3.8%), 11190 (3.4%) |
| report-Q11-100 | 420 | IDs 29.8%, Snappy 20.5%, Group offsets 18.6%, Measure loop 16.2% | 6098 (4.0%), 11414 (4.0%), 1658 (3.6%), 2631 (3.6%), 4539 (3.6%) |
| report-Q14-100 | 3,677 | Byte lookup 20.3%, Snappy 19.0%, Reserve and copy 10.0%, Group offsets 8.8% | 5671 (7.0%), 5409 (3.8%), 5429 (3.8%), 5422 (3.3%), 6112 (3.0%) |
| report-Q15-100 | 4,316 | Byte lookup 20.2%, Snappy 17.1%, Group offsets 8.5%, Reserve and copy 8.3% | 5671 (5.4%), 5429 (4.8%), 11255 (4.7%), 5409 (4.1%), 5422 (3.3%) |
| phrases100 | 2,372 | Byte lookup 27.7%, Snappy 26.8%, Reserve and copy 18.3%, Byte hash 7.5% | 5671 (12.6%), 5409 (5.7%), 5429 (5.3%), 5422 (5.2%), 8677 (3.0%) |
| google100 | 3,527 | Snappy 68.3%, Contains 22.9%, Byte spans 3.7%, Other 2.3% | 8677 (10.0%), 9740 (7.6%), 8696 (7.2%), 11892 (6.2%), 9750 (6.0%) |
| self-spread-group | 58 | Byte hash 34.5%, Byte lookup 15.5%, Counters 15.5%, Byte batch 13.8% | 5396 (13.8%), 5679 (12.1%), 5578 (8.6%), 10561 (6.9%), 11830 (6.9%) |
| self-many-group | 407 | Byte lookup 31.2%, Counters 28.3%, Reserve and copy 11.5%, Publish 8.4% | 10573 (8.1%), 5578 (5.9%), 5407 (5.4%), 5748 (5.4%), 5396 (4.9%) |
| pairs-taxi | 2,321 | Partition log 62.7%, Pair lookup 9.3%, Measure loop 5.3%, Pair insert 5.0% | 11130 (50.4%), 11107 (5.1%), 5997 (3.5%), 11069 (2.8%), 11114 (2.2%) |
| composite-wide | 447 | Pair lookup 49.2%, Pair insert 36.9%, Measure loop 3.4%, Pair counts 2.7% | 5984 (40.5%), 6018 (21.0%), 6014 (11.9%), 5986 (3.6%), 6180 (2.7%) |
| distinct-wide | 30 | Other 20.0%, Counter mapping 20.0%, Measure loop 10.0%, Pair hash 10.0% | 11069 (20.0%), 1648 (6.7%), 6118 (6.7%), 11130 (6.7%), 180 (3.3%) |
| exact-URL-8 | 1,156 | Byte lookup 26.6%, Reserve and copy 23.6%, Snappy 19.3%, Byte hash 13.1% | 5671 (18.9%), 5407 (8.9%), 5450 (8.0%), 5402 (5.7%), 8677 (2.9%) |

[Raw samples](span-int-profile.csv) · [Checksums](span-int-profile.log)
