## Sampled CPU locations in v47

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 9,769 | Byte lookup 31.8%, Snappy 25.8%, Reserve and copy 23.6%, Byte hash 5.2% | 5671 (20.7%), 8989 (10.0%), 5407 (6.1%), 8707 (3.5%), 5429 (3.4%) |
| top100 | 3,066 | Byte lookup 27.8%, Snappy 26.4%, Reserve and copy 16.4%, Byte hash 8.0% | 5671 (11.6%), 5429 (6.2%), 5409 (5.1%), 5422 (4.9%), 1306 (3.6%) |
| report-Q9-100 | 2,584 | Pair reduction 24.3%, Partition log 21.8%, Measure loop 16.3%, IDs 10.3% | 11130 (19.0%), 11184 (9.0%), 11426 (6.6%), 11414 (3.6%), 11190 (3.0%) |
| report-Q11-100 | 643 | IDs 33.3%, Snappy 22.1%, Measure loop 18.2%, Other 9.5% | 11130 (5.8%), 12109 (5.4%), 11430 (4.4%), 4542 (4.2%), 1658 (3.7%) |
| report-Q14-100 | 5,308 | Byte lookup 20.8%, Snappy 19.8%, Reserve and copy 13.2%, Pair reduction 9.0% | 5671 (9.8%), 5429 (4.0%), 5409 (3.6%), 5422 (3.2%), 11130 (2.7%) |
| report-Q15-100 | 6,616 | Byte lookup 22.2%, Snappy 18.2%, Reserve and copy 12.6%, Inline pair 7.0% | 5671 (9.6%), 11255 (4.2%), 5429 (4.2%), 5422 (3.4%), 5409 (3.2%) |
| google100 | 17,274 | Snappy 86.0%, Contains 9.6%, Other 1.6%, Byte spans 1.6% | 8707 (20.4%), 9761 (20.2%), 8677 (5.1%), 9760 (4.3%), 8706 (4.1%) |
| users100 | 2,671 | Integer partition 49.9%, Integer reduction phase 29.1%, IDs 11.6%, Snappy 7.0% | 10237 (40.7%), 10325 (10.8%), 10332 (9.5%), 10235 (4.2%), 9605 (2.5%) |
| original37 | 259 | Reserve and copy 46.3%, Byte lookup 18.1%, Snappy 9.7%, Byte hash 7.3% | 5671 (42.9%), 5407 (6.2%), 5429 (6.2%), 5409 (2.7%), 5402 (2.3%) |
| original38 | 91 | Byte lookup 28.6%, Other 17.6%, Publish 12.1%, Reserve and copy 11.0% | 5407 (14.3%), 5450 (12.1%), 5671 (7.7%), 5429 (6.6%), 16 (4.4%) |
| exact-Title-8 | 1,741 | Snappy 35.1%, Byte lookup 19.4%, Reserve and copy 17.9%, Byte hash 16.0% | 5671 (14.1%), 5402 (6.0%), 8677 (4.5%), 9740 (4.0%), 9750 (4.0%) |
| exact-URL-8 | 3,587 | Reserve and copy 38.1%, Byte lookup 19.3%, Snappy 17.5%, Byte hash 11.6% | 5671 (32.8%), 5402 (3.7%), 5450 (3.5%), 10129 (2.6%), 5407 (2.5%) |
| self-many-group | 930 | Byte lookup 31.9%, Counters 21.1%, Publish 16.7%, Reserve and copy 7.8% | 5450 (12.7%), 5407 (11.4%), 10104 (4.3%), 5396 (4.0%), 5754 (4.0%) |
| many-dense-SNAPPY-group | 2,519 | Byte lookup 47.1%, Counters 10.0%, Reserve and copy 9.0%, Byte hash 8.0% | 5407 (16.8%), 6157 (15.0%), 5671 (8.4%), 10532 (6.4%), 5450 (6.1%) |
| pairs-taxi | 4,190 | Partition log 58.5%, Pair lookup 11.0%, Pair reduction 6.3%, Measure loop 5.2% | 11130 (46.7%), 11169 (4.0%), 11107 (3.7%), 5984 (3.4%), 5997 (2.3%) |
| pairs-runs | 23 | Measure loop 52.2%, Other 21.7%, Integer grouping 13.0%, Partition log 8.7% | 5968 (17.4%), 1648 (13.0%), 2071 (13.0%), 2067 (8.7%), 2088 (8.7%) |
| composite-wide | 1,225 | Pair insert 45.3%, Pair lookup 44.7%, Measure loop 3.4%, Counter mapping 1.7% | 5984 (40.7%), 6014 (24.7%), 6018 (17.7%), 5986 (2.5%), 7808 (2.0%) |
| composite-one | 141 | Measure loop 18.4%, Pair counts 16.3%, Byte lookup 15.6%, Inline pair 11.3% | 2061 (5.7%), 11255 (5.7%), 5671 (5.0%), 8992 (4.3%), 5244 (3.5%) |
| mix-high | 420 | Pair lookup 57.1%, Pair insert 31.2%, Measure loop 3.3%, Counter mapping 2.4% | 5984 (54.3%), 6018 (17.4%), 6014 (11.2%), 7808 (2.9%), 11069 (2.4%) |
| mix-dense | 51 | Pair lookup 51.0%, Pair counts 17.6%, Measure loop 7.8%, Inline pair 7.8% | 5987 (23.5%), 5904 (21.6%), 11249 (5.9%), 2067 (3.9%), 11302 (3.9%) |
| large-12-exact | 3,058 | Byte lookup 60.0%, Reserve and copy 21.2%, Publish 6.3%, Byte hash 6.3% | 5429 (23.1%), 5409 (19.6%), 5671 (12.2%), 5407 (3.5%), 5450 (3.0%) |
| URL | 25 | Snappy 68.0%, Byte spans 20.0%, Other 12.0% | 9740 (16.0%), 9856 (16.0%), 8677 (12.0%), 2631 (8.0%), 8696 (8.0%) |
| Title | 425 | Snappy 89.9%, Byte spans 7.5%, Other 1.9%, IDs 0.7% | 8677 (12.5%), 9740 (10.4%), 9738 (10.1%), 8696 (8.7%), 9750 (8.2%) |

[Raw samples](v47-profile.csv) · [Checksums](v47-profile.log)
