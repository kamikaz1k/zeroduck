## Sampled CPU locations in v35

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 5,668 | Byte lookup 41.8%, Snappy 15.3%, Reserve and copy 14.5%, Byte hash 9.1% | 5429 (10.9%), 5671 (10.6%), 5409 (7.2%), 5412 (6.5%), 5422 (6.0%) |
| top100 | 5,795 | Byte lookup 41.4%, Reserve and copy 15.0%, Snappy 14.4%, Byte spans 7.3% | 5671 (11.3%), 5429 (10.8%), 5409 (7.0%), 5422 (6.0%), 5412 (5.6%) |
| users100 | 2,596 | Integer set 86.5%, IDs 8.7%, Snappy 3.2%, Other 1.5% | 5850 (24.3%), 5861 (9.2%), 5854 (7.7%), 5864 (5.3%), 5845 (5.0%) |
| phrases8 | 340 | Byte lookup 22.4%, Snappy 20.3%, Reserve and copy 18.8%, Byte spans 11.5% | 5671 (12.6%), 5409 (7.4%), 5429 (5.6%), 5396 (3.5%), 5384 (3.2%) |
| top8 | 380 | Byte lookup 21.8%, Snappy 17.6%, Publish 17.6%, Reserve and copy 13.7% | 5450 (15.8%), 5671 (8.4%), 5409 (7.9%), 5429 (6.8%), 1306 (2.9%) |
| many-dense-NONE-group | 1,466 | Byte lookup 71.8%, Counters 9.2%, Byte hash 6.4%, Publish 4.5% | 5422 (24.3%), 8987 (10.0%), 5713 (5.8%), 8992 (5.7%), 5430 (4.2%) |
| spread-sparse-NONE-group | 24 | Counters 50.0%, Other 20.8%, Byte spans 16.7%, Byte lookup 8.3% | 8320 (16.7%), 2819 (8.3%), 2845 (8.3%), 5244 (8.3%), 5750 (8.3%) |
| original37 | 202 | Byte lookup 27.7%, Publish 20.8%, Reserve and copy 19.8%, Snappy 12.4% | 5450 (18.8%), 5671 (13.4%), 5429 (8.4%), 5407 (5.4%), 8989 (4.5%) |
| original38 | 64 | Publish 39.1%, Byte lookup 20.3%, Snappy 10.9%, Byte hash 7.8% | 5450 (35.9%), 5407 (7.8%), 5671 (4.7%), 5396 (3.1%), 5429 (3.1%) |
| google100 | 5,080 | Snappy 61.0%, Contains 31.9%, Byte spans 3.4%, Other 2.2% | 8677 (9.4%), 9530 (7.6%), 9516 (7.5%), 9740 (6.8%), 8696 (6.8%) |
| lineitem | 529 | Snappy 84.9%, Integer reduction 9.6%, Other 2.6%, IDs 2.5% | 9799 (33.1%), 9803 (15.1%), 9777 (10.0%), 9771 (6.4%), 9775 (3.0%) |
| Title | 423 | Snappy 90.3%, Byte spans 7.8%, Other 1.2%, Read hints 0.5% | 8677 (12.8%), 9740 (11.6%), 8696 (11.1%), 9738 (8.7%), 9750 (8.5%) |
| URL | 213 | Snappy 86.9%, Byte spans 11.3%, Other 1.4%, IDs 0.5% | 8677 (12.7%), 9750 (12.2%), 9740 (10.8%), 8696 (10.3%), 9738 (9.4%) |

[Raw samples](v35-profile.csv) · [Checksums](v35-profile.log)
