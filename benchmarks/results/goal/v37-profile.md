## Sampled CPU locations in v37

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| users100 | 1,035 | Integer reduction phase 39.4%, Integer partition 27.5%, IDs 20.8%, Snappy 9.4% | 10325 (16.5%), 10237 (15.8%), 10332 (11.2%), 10235 (5.5%), 9605 (4.5%) |
| phrases100 | 3,929 | Byte lookup 42.1%, Snappy 22.2%, Reserve and copy 16.4%, Byte hash 6.9% | 5671 (13.9%), 5429 (11.8%), 5409 (8.7%), 5412 (6.7%), 5422 (6.2%) |
| top100 | 3,819 | Byte lookup 40.5%, Snappy 21.9%, Reserve and copy 13.1%, Byte hash 6.7% | 5429 (10.8%), 5671 (10.3%), 5409 (7.3%), 5412 (6.7%), 5422 (6.7%) |
| phrases8 | 228 | Snappy 27.2%, Reserve and copy 20.2%, Byte lookup 18.9%, Byte hash 11.8% | 5671 (16.7%), 5409 (7.9%), 5429 (7.5%), 9750 (4.4%), 1306 (3.9%) |
| top8 | 216 | Snappy 30.1%, Byte lookup 21.8%, Reserve and copy 19.0%, Byte hash 8.8% | 5671 (15.7%), 5409 (12.0%), 5429 (6.5%), 1306 (5.1%), 9740 (4.2%) |
| original37 | 238 | Reserve and copy 30.3%, Byte lookup 19.3%, Publish 15.5%, Snappy 13.4% | 5671 (29.0%), 5450 (13.4%), 5429 (7.1%), 5407 (3.8%), 8989 (3.8%) |
| original38 | 58 | Byte lookup 22.4%, Publish 20.7%, Byte spans 15.5%, Counters 13.8% | 5450 (19.0%), 5407 (12.1%), 2845 (5.2%), 5402 (5.2%), 5409 (5.2%) |
| Title | 511 | Snappy 91.2%, Byte spans 6.3%, Other 2.3%, IDs 0.2% | 8677 (12.9%), 9738 (11.5%), 8696 (11.0%), 9750 (10.6%), 9740 (9.2%) |
| URL | 243 | Snappy 80.7%, Byte spans 17.3%, Other 2.1% | 8677 (16.9%), 8696 (13.6%), 9750 (7.8%), 9856 (7.4%), 9740 (5.3%) |
| google100 | 7,032 | Snappy 66.6%, Contains 26.9%, Byte spans 3.2%, Other 1.9% | 8707 (7.5%), 9761 (7.2%), 8677 (7.0%), 9516 (6.2%), 9530 (6.1%) |
| lineitem | 562 | Snappy 84.9%, Integer reduction 10.3%, IDs 2.3%, Other 2.0% | 9799 (35.2%), 9803 (13.0%), 9771 (7.1%), 9777 (6.6%), 9800 (3.6%) |
| self-hot-group | 114 | Counters 33.3%, Byte lookup 27.2%, Byte hash 24.6%, Reserve and copy 6.1% | 5396 (14.9%), 10095 (10.5%), 10079 (7.9%), 5413 (7.0%), 5578 (6.1%) |
| self-spread-group | 104 | Byte lookup 38.5%, Counters 25.0%, Byte hash 21.2%, Other 7.7% | 5704 (11.5%), 10095 (9.6%), 6548 (6.7%), 10119 (6.7%), 5396 (5.8%) |
| many-dense-NONE-group | 1,070 | Byte lookup 48.4%, Byte hash 23.0%, Counters 13.7%, Publish 5.4% | 5422 (22.2%), 5396 (15.0%), 5713 (5.0%), 5450 (4.5%), 5402 (4.3%) |

[Raw samples](v37-profile.csv) · [Checksums](v37-profile.log)
