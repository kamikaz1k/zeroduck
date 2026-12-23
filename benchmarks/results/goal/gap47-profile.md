## Sampled CPU locations in gap-fast

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 3,343 | Byte lookup 29.5%, Snappy 27.6%, Reserve and copy 15.0%, Byte hash 8.8% | 10138 (7.1%), 5429 (5.9%), 5409 (5.3%), 5422 (4.7%), 5407 (3.5%) |
| top100 | 3,110 | Byte lookup 28.2%, Snappy 28.1%, Reserve and copy 12.6%, Byte hash 8.0% | 5429 (6.7%), 10138 (5.8%), 5422 (5.4%), 5409 (4.5%), 8677 (3.2%) |
| report-Q14-100 | 4,663 | Snappy 20.3%, Byte lookup 19.3%, Group offsets 9.2%, Pair reduction 8.8% | 5429 (4.5%), 10138 (4.0%), 5422 (3.5%), 5409 (3.5%), 6112 (3.0%) |
| report-Q15-100 | 5,614 | Byte lookup 17.9%, Snappy 17.1%, Reserve and copy 10.0%, Group offsets 8.2% | 10138 (5.3%), 11255 (4.5%), 5429 (3.7%), 5422 (3.3%), 5409 (2.9%) |
| original37 | 117 | Reserve and copy 32.5%, Byte lookup 19.7%, Snappy 12.0%, Other 10.3% | 10138 (22.2%), 5429 (7.7%), 5409 (5.1%), 5450 (4.3%), 5407 (3.4%) |
| original38 | 31 | Byte lookup 35.5%, Byte hash 12.9%, Reserve and copy 12.9%, Other 9.7% | 5407 (25.8%), 5402 (6.5%), 10129 (6.5%), 10138 (6.5%), 797 (3.2%) |
| exact-URL-8 | 1,115 | Reserve and copy 24.4%, Byte lookup 22.9%, Snappy 20.4%, Byte hash 16.5% | 10138 (14.2%), 5402 (6.5%), 10127 (3.9%), 5429 (3.0%), 8696 (3.0%) |
| exact-Title-8 | 1,814 | Snappy 33.2%, Byte lookup 20.0%, Byte hash 17.5%, Reserve and copy 17.2% | 10138 (11.6%), 5402 (7.2%), 8677 (5.1%), 10127 (4.4%), 9750 (3.9%) |
| large-8-exact | 2,584 | Byte lookup 42.4%, Reserve and copy 31.4%, Publish 11.4%, Byte hash 7.4% | 5671 (21.9%), 5409 (14.2%), 5429 (10.8%), 5407 (8.0%), 5450 (7.5%) |
| short-variable-group | 2 | Byte lookup 50.0%, Counters 50.0% | 5413 (50.0%), 5550 (50.0%) |
| self-many-group | 469 | Counters 30.5%, Byte lookup 24.3%, Byte hash 13.9%, Reserve and copy 9.6% | 5396 (8.3%), 5578 (6.4%), 5748 (5.1%), 5754 (4.5%), 5452 (3.8%) |

[Raw samples](gap47-profile.csv) · [Checksums](gap47-profile.log)
