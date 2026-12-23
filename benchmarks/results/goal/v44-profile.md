## Sampled CPU locations in v44

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 4,070 | Measure loop 21.7%, Pair reduction 21.5%, Integer grouping 16.1%, Partition log 13.3% | 11184 (11.1%), 11130 (11.0%), 4686 (5.3%), 11190 (4.3%), 5894 (4.2%) |
| report-Q11-100 | 1,051 | IDs 29.7%, Group offsets 24.9%, Measure loop 22.5%, Snappy 12.7% | 6113 (9.6%), 797 (8.1%), 2088 (7.3%), 2070 (6.0%), 2061 (5.8%) |
| report-Q14-100 | 7,438 | Byte lookup 30.0%, Snappy 14.8%, Group offsets 9.3%, Reserve and copy 8.3% | 5429 (8.5%), 5671 (6.5%), 5412 (5.5%), 5409 (5.2%), 5422 (4.8%) |
| report-Q15-100 | 6,731 | Byte lookup 30.0%, Snappy 13.8%, Group offsets 9.0%, Reserve and copy 7.3% | 5429 (8.8%), 5412 (5.9%), 5671 (5.6%), 5409 (5.3%), 5422 (4.8%) |
| phrases100 | 4,455 | Byte lookup 34.3%, Snappy 24.1%, Reserve and copy 18.3%, Byte hash 8.1% | 5671 (14.0%), 5429 (8.0%), 5409 (7.6%), 5422 (4.9%), 5412 (3.7%) |
| top100 | 4,473 | Byte lookup 34.7%, Snappy 22.0%, Reserve and copy 19.0%, Byte hash 6.9% | 5671 (14.5%), 5429 (8.7%), 5409 (7.0%), 5422 (5.4%), 5412 (4.1%) |
| google100 | 7,041 | Snappy 61.2%, Contains 31.5%, Byte spans 3.7%, Other 1.9% | 8677 (8.6%), 9516 (7.6%), 9530 (7.5%), 9740 (6.8%), 9750 (6.3%) |
| original37 | 400 | Reserve and copy 40.5%, Byte lookup 18.0%, Snappy 14.0%, Other 8.5% | 5671 (38.2%), 5407 (6.2%), 5429 (5.2%), 5450 (3.8%), 8346 (2.5%) |
| original38 | 115 | Byte lookup 31.3%, Other 17.4%, Counters 13.0%, Publish 12.2% | 5407 (19.1%), 5450 (11.3%), 5429 (5.2%), 5402 (3.5%), 2631 (2.6%) |
| composite-hot | 51 | Other 25.5%, Pair counts 15.7%, Snappy 11.8%, Measure loop 9.8% | 3096 (15.7%), 11255 (7.8%), 2089 (5.9%), 1688 (3.9%), 5392 (3.9%) |
| composite-one | 247 | Byte lookup 16.2%, Byte hash 15.4%, Byte spans 14.6%, Inline pair 10.5% | 5392 (12.6%), 5520 (6.9%), 11255 (6.1%), 5429 (5.7%), 5409 (4.9%) |
| composite-wide | 302 | Pair lookup 38.1%, Pair insert 33.1%, Measure loop 6.0%, Pair counts 5.6% | 5984 (18.5%), 6018 (14.9%), 6014 (12.3%), 5986 (11.3%), 6180 (4.0%) |
| composite-sparse | 8 | Group offsets 25.0%, Snappy 25.0%, Byte lookup 12.5%, Byte spans 12.5% | 5407 (12.5%), 5528 (12.5%), 6093 (12.5%), 6113 (12.5%), 7433 (12.5%) |
| pairs-runs | 19 | Measure loop 36.8%, Other 26.3%, Integer grouping 26.3%, Counter mapping 5.3% | 4686 (26.3%), 1648 (15.8%), 5888 (15.8%), 1397 (5.3%), 2071 (5.3%) |
| pairs-shuffled | 163 | Partition log 46.6%, Measure loop 17.8%, Integer grouping 10.4%, Pair reduction 10.4% | 11130 (41.7%), 4686 (4.9%), 6118 (4.3%), 11069 (4.3%), 5894 (3.7%) |
| exact-URL-8 | 2,135 | Reserve and copy 37.0%, Byte lookup 24.5%, Snappy 15.8%, Byte hash 10.7% | 5671 (32.0%), 5407 (8.3%), 5402 (3.3%), 5450 (2.8%), 5429 (2.3%) |
| exact-Title-8 | 2,256 | Snappy 28.4%, Reserve and copy 25.5%, Byte lookup 21.2%, Byte hash 15.3% | 5671 (20.9%), 5407 (6.0%), 5402 (5.6%), 8677 (3.9%), 8696 (3.7%) |
| self-many-group | 567 | Byte lookup 40.2%, Counters 22.4%, Byte hash 14.8%, Reserve and copy 9.7% | 10573 (12.5%), 6157 (8.1%), 8992 (5.5%), 5396 (5.1%), 5578 (3.9%) |

[Raw samples](v44-profile.csv) · [Checksums](v44-profile.log)
