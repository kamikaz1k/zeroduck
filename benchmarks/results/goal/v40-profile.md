## Sampled CPU locations in v40

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| original37 | 123 | Reserve and copy 26.8%, Byte lookup 19.5%, Snappy 15.4%, Byte hash 10.6% | 5671 (22.8%), 5429 (7.3%), 5409 (6.5%), 5402 (4.1%), 8677 (3.3%) |
| original38 | 26 | Byte lookup 34.6%, Other 11.5%, Reserve and copy 11.5%, Counters 11.5% | 5407 (11.5%), 5671 (7.7%), 8320 (7.7%), 10152 (7.7%), 131 (3.8%) |
| phrases8 | 349 | Snappy 26.1%, Byte lookup 24.1%, Reserve and copy 20.9%, Publish 12.9% | 5407 (16.0%), 5671 (12.9%), 5450 (10.3%), 5409 (3.7%), 1306 (3.2%) |
| top8 | 264 | Snappy 27.3%, Reserve and copy 25.4%, Byte hash 11.7%, Byte lookup 11.0% | 5671 (17.8%), 5409 (5.3%), 1306 (4.5%), 5402 (3.8%), 9740 (3.8%) |
| self-spread-group | 161 | Byte lookup 23.6%, Counters 23.6%, Byte hash 21.7%, Byte spans 8.7% | 5396 (11.2%), 5578 (6.8%), 5679 (6.2%), 8992 (6.2%), 10561 (5.0%) |
| self-many-group | 689 | Byte lookup 40.1%, Counters 18.7%, Publish 13.1%, Byte hash 12.0% | 10573 (20.3%), 5452 (12.0%), 5671 (4.6%), 5682 (4.4%), 5748 (4.2%) |
| exact-URL-8 | 1,374 | Reserve and copy 24.7%, Byte lookup 24.1%, Snappy 20.5%, Byte hash 15.4% | 5671 (18.8%), 5402 (4.7%), 5407 (4.3%), 10127 (3.8%), 5429 (3.3%) |
| exact-Title-8 | 1,933 | Snappy 34.8%, Byte lookup 18.8%, Reserve and copy 18.7%, Byte hash 15.3% | 5671 (15.1%), 5402 (5.9%), 8677 (4.9%), 8696 (3.8%), 9740 (3.7%) |
| phrases100 | 4,346 | Byte lookup 32.5%, Snappy 24.7%, Reserve and copy 18.9%, Byte hash 7.8% | 5671 (15.0%), 5429 (7.8%), 5409 (6.0%), 5422 (5.4%), 5412 (3.8%) |
| top100 | 5,158 | Byte lookup 33.1%, Snappy 24.0%, Reserve and copy 18.3%, Byte hash 7.2% | 5671 (14.5%), 5429 (7.3%), 5409 (6.1%), 5422 (4.9%), 5407 (4.6%) |
| google100 | 7,593 | Snappy 60.3%, Contains 32.2%, Byte spans 4.1%, Other 1.7% | 8677 (8.3%), 9530 (7.6%), 9516 (7.4%), 8696 (6.8%), 9740 (6.5%) |

[Raw samples](v40-profile.csv) · [Checksums](v40-profile.log)
