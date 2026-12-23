## Sampled CPU locations in v45

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| report-Q9-100 | 4,683 | Partition log 22.1%, Integer grouping 18.1%, Pair reduction 17.9%, Measure loop 14.2% | 11130 (19.1%), 11184 (6.6%), 4686 (6.4%), 11426 (5.1%), 11414 (3.5%) |
| report-Q11-100 | 1,052 | IDs 43.4%, Snappy 16.5%, Measure loop 13.0%, Group offsets 11.3% | 797 (14.6%), 804 (6.0%), 809 (4.6%), 11430 (4.1%), 11130 (3.6%) |
| report-Q14-100 | 8,285 | Byte lookup 17.9%, Snappy 17.4%, Reserve and copy 16.1%, Group offsets 8.8% | 5671 (13.3%), 5407 (3.7%), 5409 (3.2%), 6112 (3.0%), 5429 (2.9%) |
| report-Q15-100 | 7,493 | Byte lookup 18.2%, Reserve and copy 15.8%, Snappy 14.7%, Group offsets 8.2% | 5671 (12.9%), 11255 (4.3%), 5429 (3.7%), 5422 (3.2%), 5409 (3.2%) |
| phrases100 | 4,952 | Byte lookup 29.6%, Reserve and copy 24.5%, Snappy 23.0%, Byte hash 7.3% | 5671 (19.6%), 5409 (5.0%), 5429 (5.0%), 5407 (4.9%), 5422 (4.8%) |
| top100 | 6,467 | Reserve and copy 28.6%, Byte lookup 25.6%, Snappy 20.2%, Byte hash 6.7% | 5671 (24.4%), 5429 (4.6%), 5407 (4.6%), 5409 (4.4%), 5422 (4.1%) |
| google100 | 7,474 | Snappy 59.2%, Contains 32.9%, Byte spans 4.2%, Other 1.9% | 8677 (8.9%), 9516 (7.6%), 9530 (7.5%), 9740 (7.1%), 8696 (6.8%) |
| original37 | 116 | Byte lookup 31.0%, Byte hash 19.0%, Reserve and copy 18.1%, Snappy 9.5% | 5671 (15.5%), 5407 (11.2%), 5409 (8.6%), 5429 (6.0%), 10122 (5.2%) |
| original38 | 31 | Counters 22.6%, Byte lookup 19.4%, Reserve and copy 16.1%, Snappy 12.9% | 5407 (16.1%), 5671 (9.7%), 1257 (6.5%), 8312 (6.5%), 8320 (6.5%) |
| composite-hot | 24 | Snappy 16.7%, Group offsets 16.7%, Pair counts 16.7%, Byte lookup 12.5% | 1257 (8.3%), 6093 (8.3%), 11255 (8.3%), 11295 (8.3%), 2061 (4.2%) |
| composite-one | 187 | Measure loop 18.7%, Pair counts 15.0%, Byte lookup 11.8%, Byte spans 11.2% | 7808 (11.8%), 11255 (5.9%), 4788 (5.3%), 5671 (4.8%), 2061 (2.7%) |
| composite-wide | 282 | Pair lookup 39.0%, Pair insert 34.0%, Measure loop 5.3%, Counter mapping 5.3% | 5984 (21.6%), 6014 (18.1%), 5986 (13.1%), 6018 (6.4%), 11069 (5.3%) |
| composite-sparse | 26 | Byte lookup 53.8%, Other 11.5%, Publish 11.5%, Byte spans 7.7% | 5407 (53.8%), 5450 (11.5%), 1648 (3.8%), 2061 (3.8%), 4780 (3.8%) |
| pairs-runs | 8 | Other 50.0%, Measure loop 37.5%, Partition log 12.5% | 1648 (37.5%), 1395 (12.5%), 5888 (12.5%), 5894 (12.5%), 7808 (12.5%) |
| pairs-shuffled | 110 | Partition log 40.9%, Measure loop 21.8%, Integer grouping 17.3%, Other 10.0% | 11130 (35.5%), 4686 (9.1%), 5891 (4.5%), 5894 (4.5%), 11107 (4.5%) |
| exact-URL-8 | 3,388 | Reserve and copy 36.8%, Byte lookup 25.0%, Snappy 16.1%, Byte hash 9.9% | 5671 (32.4%), 5407 (12.1%), 5402 (3.3%), 5450 (3.2%), 10127 (2.4%) |
| exact-Title-8 | 1,852 | Snappy 30.6%, Reserve and copy 26.0%, Byte lookup 17.9%, Byte hash 14.6% | 5671 (20.7%), 5402 (6.1%), 9740 (4.0%), 9750 (3.9%), 8696 (3.7%) |
| self-many-group | 746 | Byte lookup 33.9%, Counters 26.3%, Byte hash 15.8%, Reserve and copy 8.2% | 10573 (8.6%), 10104 (6.3%), 6157 (5.9%), 5452 (5.0%), 5671 (5.0%) |

[Raw samples](v45-profile.csv) · [Checksums](v45-profile.log)
