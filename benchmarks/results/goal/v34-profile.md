## Sampled CPU locations in v34

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| phrases100 | 7,374 | Byte lookup 37.5%, Reserve and copy 20.5%, Snappy 15.3%, Byte hash 7.2% | 5671 (17.5%), 5429 (9.2%), 5409 (6.2%), 5422 (5.2%), 5412 (5.0%) |
| top100 | 5,158 | Byte lookup 40.1%, Snappy 15.5%, Reserve and copy 11.0%, Counters 8.0% | 5429 (9.8%), 5409 (7.5%), 5671 (6.9%), 5412 (6.0%), 5422 (5.9%) |
| users100 | 1,713 | Integer set 87.1%, IDs 5.9%, Snappy 4.6%, Other 2.5% | 5850 (16.1%), 5854 (11.5%), 5861 (7.5%), 5864 (6.6%), 9670 (4.6%) |
| google100 | 8,801 | Snappy 62.7%, Contains 21.2%, Other 10.4%, Byte spans 4.8% | 9735 (7.6%), 9766 (7.5%), 9740 (7.1%), 8677 (5.5%), 9530 (5.3%) |
| lineitem | 504 | Snappy 85.1%, Integer reduction 7.5%, Other 3.8%, IDs 3.6% | 1261 (21.2%), 1259 (6.9%), 1296 (6.7%), 1312 (6.5%), 1253 (6.3%) |
| taxi | 58 | IDs 48.3%, Integer reduction 24.1%, Snappy 19.0%, Other 8.6% | 4470 (15.5%), 1648 (8.6%), 9327 (6.9%), 9460 (6.9%), 4487 (5.2%) |
| original37 | 242 | Reserve and copy 26.4%, Byte lookup 22.3%, Publish 14.0%, Snappy 12.4% | 5671 (19.4%), 5450 (13.6%), 5407 (5.8%), 5429 (5.0%), 5409 (3.7%) |
| original38 | 75 | Byte lookup 30.7%, Publish 24.0%, Snappy 16.0%, Byte hash 6.7% | 5450 (22.7%), 5407 (18.7%), 5429 (6.7%), 4537 (2.7%), 5671 (2.7%) |
| Title | 566 | Snappy 82.9%, Byte spans 9.7%, Other 7.4% | 9740 (14.5%), 9753 (8.8%), 8686 (8.3%), 8677 (7.6%), 8696 (7.6%) |
| URL | 334 | Snappy 74.6%, Other 14.7%, Byte spans 10.8% | 9740 (11.4%), 8677 (8.4%), 8686 (6.9%), 8696 (5.1%), 9733 (4.8%) |
| MobilePhoneModel | 10 | Other 70.0%, IDs 20.0%, Snappy 10.0% | 587 (40.0%), 588 (20.0%), 768 (10.0%), 796 (10.0%), 1676 (10.0%) |
| adcount | 1 | Other 100.0% | 8529 (100.0%) |
| many-dense-NONE-group | 1,230 | Byte lookup 60.5%, Reserve and copy 13.0%, Counters 10.1%, Publish 6.1% | 5422 (19.3%), 5671 (12.4%), 8987 (6.7%), 5407 (5.3%), 5450 (5.0%) |
| spread-dense-NONE-group | 91 | Counters 49.5%, Byte lookup 18.7%, Byte spans 13.2%, Byte hash 9.9% | 8316 (9.9%), 5750 (6.6%), 8320 (6.6%), 8987 (5.5%), 5753 (4.4%) |

[Raw samples](v34-profile.csv) · [Checksums](v34-profile.log)
