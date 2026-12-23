## Sampled CPU locations in v46

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 3,242 | Byte lookup 28.5%, Snappy 27.3%, Reserve and copy 16.5%, Byte hash 8.5% | 5671 (11.0%), 5429 (6.6%), 5409 (5.6%), 5422 (4.3%), 8677 (3.1%) |
| top100 | 3,451 | Snappy 26.9%, Byte lookup 26.2%, Reserve and copy 16.1%, Byte hash 8.8% | 5671 (10.6%), 5429 (5.2%), 5409 (4.9%), 5422 (4.6%), 1306 (3.1%) |
| report-Q14-100 | 5,013 | Snappy 19.8%, Byte lookup 19.6%, Group offsets 9.3%, Reserve and copy 9.3% | 5671 (5.5%), 5429 (4.0%), 5409 (3.7%), 5422 (3.6%), 6112 (3.1%) |
| report-Q15-100 | 5,171 | Byte lookup 19.7%, Snappy 17.0%, Reserve and copy 8.7%, Group offsets 8.3% | 5671 (5.6%), 11255 (4.9%), 5429 (4.5%), 5409 (3.8%), 5422 (3.4%) |
| original37 | 207 | Reserve and copy 32.9%, Byte lookup 25.1%, Snappy 13.5%, Byte hash 7.7% | 5671 (30.9%), 5429 (10.6%), 5407 (4.8%), 10127 (3.9%), 5409 (3.4%) |
| original38 | 27 | Byte lookup 37.0%, Counters 18.5%, IDs 11.1%, Other 11.1% | 5407 (25.9%), 4486 (7.4%), 10149 (7.4%), 4470 (3.7%), 5409 (3.7%) |
| exact-URL-8 | 1,495 | Reserve and copy 29.9%, Byte lookup 21.3%, Snappy 19.5%, Byte hash 14.5% | 5671 (22.5%), 5402 (4.4%), 10127 (3.5%), 10129 (3.1%), 8677 (3.0%) |
| exact-Title-8 | 1,249 | Snappy 37.2%, Byte lookup 17.9%, Reserve and copy 16.3%, Byte hash 15.9% | 5671 (9.8%), 5402 (6.8%), 8677 (6.1%), 9750 (5.3%), 9740 (4.6%) |
| large-8-exact | 1,377 | Byte lookup 51.9%, Reserve and copy 23.6%, Publish 8.1%, Byte hash 7.1% | 5409 (17.2%), 5429 (12.8%), 5671 (8.4%), 5407 (5.7%), 5442 (4.5%) |
| short-variable-group | 1 | Counters 100.0% | 5545 (100.0%) |
| self-many-group | 484 | Counters 30.4%, Byte lookup 26.4%, Byte hash 14.0%, Reserve and copy 9.5% | 5396 (6.2%), 5578 (5.4%), 5754 (5.4%), 10047 (4.8%), 5751 (4.5%) |

[Raw samples](gap47-control-profile.csv) · [Checksums](gap47-control-profile.log)
