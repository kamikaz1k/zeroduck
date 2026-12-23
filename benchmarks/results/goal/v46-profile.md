## Sampled CPU locations in v46

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 1,821 | Byte lookup 29.3%, Snappy 27.8%, Reserve and copy 17.4%, Byte hash 8.8% | 5671 (10.7%), 5409 (5.9%), 5422 (5.5%), 5429 (5.1%), 1306 (3.8%) |
| top100 | 2,370 | Byte lookup 29.0%, Snappy 25.3%, Reserve and copy 14.2%, Byte hash 8.3% | 5671 (8.6%), 5429 (6.7%), 5422 (5.7%), 5409 (5.0%), 5407 (3.1%) |
| report-Q9-100 | 2,561 | Partition log 32.3%, Pair reduction 18.1%, Measure loop 14.9%, Snappy 8.7% | 11130 (29.4%), 11184 (6.8%), 11426 (5.2%), 11414 (3.4%), 1656 (3.3%) |
| report-Q11-100 | 326 | IDs 35.0%, Snappy 17.5%, Measure loop 16.9%, Group offsets 15.0% | 11430 (4.6%), 6098 (4.0%), 797 (3.4%), 1658 (3.1%), 4542 (3.1%) |
| report-Q14-100 | 3,164 | Byte lookup 19.7%, Snappy 19.0%, Group offsets 9.3%, Reserve and copy 9.0% | 5671 (5.6%), 5429 (4.3%), 5422 (4.0%), 5409 (3.8%), 6112 (3.4%) |
| report-Q15-100 | 3,198 | Byte lookup 18.7%, Snappy 18.4%, Group offsets 9.3%, Reserve and copy 8.7% | 11255 (4.8%), 5671 (4.8%), 5429 (4.2%), 5409 (3.6%), 5422 (3.6%) |
| google100 | 3,321 | Snappy 69.9%, Contains 21.9%, Byte spans 3.3%, Other 2.4% | 8677 (9.0%), 9740 (8.9%), 8696 (7.7%), 9750 (7.6%), 11892 (6.3%) |
| users100 | 1,009 | Integer reduction phase 42.0%, Integer partition 30.5%, IDs 17.7%, Snappy 6.9% | 10237 (18.3%), 10325 (17.8%), 10332 (13.3%), 9609 (4.3%), 10235 (3.8%) |
| original37 | 144 | Byte lookup 27.8%, Reserve and copy 18.1%, Byte hash 16.7%, Snappy 9.7% | 5671 (16.7%), 5407 (14.6%), 5429 (5.6%), 10127 (5.6%), 5409 (4.2%) |
| original38 | 24 | Byte lookup 37.5%, IDs 16.7%, Counters 16.7%, Byte spans 12.5% | 5407 (33.3%), 4537 (8.3%), 4486 (4.2%), 5402 (4.2%), 5409 (4.2%) |
| exact-Title-8 | 718 | Snappy 39.7%, Byte hash 17.7%, Reserve and copy 15.6%, Byte lookup 13.9% | 5671 (10.6%), 5402 (7.8%), 8696 (6.3%), 8677 (5.3%), 10127 (5.0%) |
| exact-URL-8 | 698 | Reserve and copy 23.2%, Byte lookup 22.3%, Snappy 21.5%, Byte hash 17.8% | 5671 (14.2%), 5402 (5.3%), 10127 (3.7%), 10129 (3.7%), 10152 (3.2%) |
| self-many-group | 362 | Counters 28.5%, Byte lookup 25.7%, Byte hash 13.8%, Reserve and copy 8.8% | 5396 (6.1%), 5450 (5.0%), 6157 (5.0%), 10104 (4.1%), 5578 (3.9%) |
| many-dense-SNAPPY-group | 889 | Byte lookup 44.9%, Counters 14.8%, Byte hash 9.9%, Byte batch 8.1% | 6157 (17.7%), 10532 (7.3%), 5407 (7.1%), 8992 (5.3%), 5396 (5.2%) |
| pairs-taxi | 1,111 | Partition log 52.7%, Pair lookup 12.4%, Measure loop 6.9%, Pair insert 6.4% | 11130 (34.6%), 11107 (8.1%), 5997 (4.6%), 11069 (3.1%), 11105 (2.7%) |
| pairs-runs | 8 | Other 50.0%, Measure loop 25.0%, Integer grouping 12.5%, Partition log 12.5% | 16 (25.0%), 5968 (25.0%), 1397 (12.5%), 1648 (12.5%), 4708 (12.5%) |
| composite-wide | 109 | Pair lookup 41.3%, Pair insert 30.3%, Measure loop 6.4%, Counter mapping 6.4% | 6014 (20.2%), 5984 (16.5%), 5986 (15.6%), 6180 (9.2%), 11069 (6.4%) |
| composite-one | 91 | Pair counts 19.8%, Measure loop 16.5%, Inline pair 16.5%, Byte lookup 12.1% | 11255 (9.9%), 7808 (6.6%), 5412 (5.5%), 11311 (5.5%), 11317 (5.5%) |
| mix-high | 54 | Pair lookup 35.2%, Pair insert 31.5%, Measure loop 9.3%, Counter mapping 5.6% | 6180 (16.7%), 5984 (13.0%), 6014 (13.0%), 6018 (9.3%), 11069 (5.6%) |
| mix-dense | 31 | Pair counts 61.3%, Inline pair 9.7%, Other 6.5%, Measure loop 6.5% | 7825 (35.5%), 11295 (12.9%), 11299 (6.5%), 259 (3.2%), 2090 (3.2%) |
| large-12-exact | 1,822 | Byte lookup 58.9%, Reserve and copy 21.0%, Byte hash 6.5%, Publish 5.7% | 5429 (21.5%), 5409 (16.9%), 5671 (10.2%), 5407 (5.4%), 5450 (4.1%) |
| URL | 123 | Snappy 81.3%, Byte spans 15.4%, Other 3.3% | 8677 (14.6%), 8696 (12.2%), 9750 (11.4%), 9856 (9.8%), 9740 (8.1%) |
| Title | 288 | Snappy 88.5%, Byte spans 9.7%, Other 1.7% | 9740 (12.2%), 8696 (11.8%), 8677 (11.1%), 9750 (8.3%), 9738 (6.6%) |

[Raw samples](v46-profile.csv) · [Checksums](v46-profile.log)
