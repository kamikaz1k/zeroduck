## Sampled CPU locations in v38

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| Title | 330 | Snappy 87.0%, Byte spans 10.0%, Other 2.7%, Read hints 0.3% | 8696 (14.2%), 8677 (12.1%), 9740 (10.9%), 9750 (10.6%), 8686 (7.6%) |
| URL | 173 | Snappy 82.7%, Byte spans 12.7%, Other 4.6% | 8677 (12.1%), 9740 (12.1%), 8696 (9.8%), 9750 (9.8%), 9738 (6.9%) |
| lineitem | 375 | Snappy 85.9%, Integer reduction 9.1%, IDs 3.2%, Other 1.9% | 9799 (33.1%), 9803 (17.1%), 9777 (8.0%), 9771 (7.5%), 9801 (3.2%) |
| original37 | 126 | Publish 20.6%, Reserve and copy 17.5%, Snappy 16.7%, Byte lookup 16.7% | 5450 (19.0%), 5671 (15.9%), 5429 (6.3%), 9740 (4.8%), 8989 (4.0%) |
| original38 | 40 | Byte lookup 25.0%, Publish 17.5%, Snappy 15.0%, Byte hash 10.0% | 5407 (17.5%), 5450 (17.5%), 5402 (7.5%), 2830 (5.0%), 5429 (5.0%) |
| phrases8 | 366 | Byte lookup 32.2%, Reserve and copy 24.6%, Snappy 19.9%, Byte hash 7.1% | 5407 (24.3%), 5671 (19.1%), 5450 (4.1%), 5429 (3.3%), 1257 (2.2%) |
| top8 | 157 | Snappy 31.8%, Reserve and copy 26.8%, Byte lookup 10.8%, Byte hash 8.9% | 5671 (21.7%), 1306 (7.0%), 5409 (3.8%), 9740 (3.2%), 1257 (2.5%) |
| self-spread-group | 62 | Counters 32.3%, Byte hash 21.0%, Byte lookup 19.4%, Reserve and copy 9.7% | 5396 (11.3%), 5578 (9.7%), 10066 (8.1%), 5750 (6.5%), 10561 (6.5%) |
| self-many-group | 411 | Byte lookup 40.1%, Counters 16.5%, Byte hash 14.6%, Publish 13.6% | 10573 (20.4%), 5452 (12.7%), 5682 (4.6%), 5396 (3.9%), 5671 (3.6%) |
| exact-URL-8 | 955 | Byte lookup 27.3%, Reserve and copy 25.4%, Snappy 20.3%, Byte hash 15.0% | 5671 (19.9%), 5402 (5.4%), 5407 (4.6%), 5409 (3.6%), 5422 (3.2%) |
| exact-Title-8 | 1,020 | Snappy 36.2%, Byte lookup 19.6%, Byte hash 17.1%, Reserve and copy 16.1% | 5671 (11.6%), 5402 (7.5%), 8677 (6.1%), 9740 (6.0%), 8696 (5.6%) |
| users100 | 809 | Integer reduction phase 41.2%, Integer partition 28.2%, IDs 19.0%, Snappy 8.2% | 10325 (16.2%), 10237 (14.3%), 10332 (11.9%), 10235 (7.0%), 9609 (4.6%) |
| phrases100 | 2,412 | Byte lookup 34.7%, Snappy 26.9%, Reserve and copy 15.1%, Byte hash 7.6% | 5671 (10.1%), 5409 (7.6%), 5429 (7.5%), 5422 (5.3%), 5412 (4.5%) |
| top100 | 2,965 | Byte lookup 30.7%, Snappy 24.6%, Reserve and copy 17.6%, Byte hash 7.6% | 5671 (14.1%), 5429 (6.8%), 5409 (6.2%), 5422 (4.6%), 5412 (4.2%) |
| google100 | 4,234 | Snappy 58.1%, Contains 33.9%, Byte spans 3.8%, Other 2.2% | 9530 (8.4%), 9516 (7.9%), 8677 (7.5%), 8696 (7.5%), 9740 (7.2%) |

[Raw samples](v38-profile.csv) · [Checksums](v38-profile.log)
