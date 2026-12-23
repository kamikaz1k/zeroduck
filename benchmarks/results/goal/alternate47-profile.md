## Sampled CPU locations in v47

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| check-pages | 2,472 | Reserve and copy 27.9%, Snappy 25.8%, Byte hash 12.5%, Byte lookup 5.8% | 5671 (22.7%), 10127 (5.9%), 8677 (3.7%), 5984 (2.9%), 9740 (2.8%) |
| check-original | 3,264 | Reserve and copy 39.9%, Snappy 27.7%, Byte hash 13.5%, Byte lookup 10.6% | 5671 (34.9%), 10127 (5.5%), 5407 (3.9%), 10122 (3.2%), 8677 (2.6%) |
| check-titles | 2,420 | Snappy 35.8%, Reserve and copy 17.6%, Byte hash 17.4%, Byte lookup 15.1% | 5671 (13.2%), 5402 (7.0%), 8677 (5.4%), 10127 (4.2%), 9740 (4.1%) |
| check-minor | 934 | Pair counts 31.7%, Pair lookup 21.9%, IDs 10.8%, Inline pair 10.5% | 7835 (11.0%), 5984 (10.5%), 11295 (7.2%), 11302 (5.2%), 6180 (3.6%) |
| check-country | 478 | Pair counts 24.1%, Inline pair 16.1%, Pair lookup 14.2%, IDs 13.4% | 11295 (6.9%), 12087 (5.2%), 11302 (5.0%), 11255 (4.8%), 5975 (4.2%) |
| check-visitors | 3,044 | Snappy 26.1%, Byte lookup 12.5%, Byte hash 11.4%, Reserve and copy 11.2% | 5671 (7.7%), 5402 (4.6%), 8677 (3.8%), 11130 (3.4%), 8696 (3.2%) |
| check-language | 297 | Partition log 34.3%, Measure loop 31.6%, IDs 11.4%, Snappy 8.4% | 11130 (30.3%), 11426 (10.8%), 11414 (8.8%), 11418 (4.0%), 11422 (3.4%) |
| check-agent | 195 | Measure loop 34.9%, Partition log 31.3%, IDs 12.3%, Snappy 7.2% | 11130 (25.1%), 11426 (10.8%), 11414 (8.7%), 11418 (7.2%), 11422 (6.7%) |
| check-prefix | 37 | Snappy 43.2%, Byte spans 35.1%, Other 16.2%, IDs 5.4% | 1306 (10.8%), 9874 (10.8%), 4797 (5.4%), 8677 (5.4%), 131 (2.7%) |
| check-referer | 638 | Snappy 63.3%, Contains 27.9%, Byte spans 5.2%, Other 3.1% | 8677 (9.6%), 9740 (8.6%), 8696 (8.5%), 11892 (6.9%), 9750 (6.0%) |

[Raw samples](alternate47-profile.csv) · [Checksums](alternate47-profile.log)
