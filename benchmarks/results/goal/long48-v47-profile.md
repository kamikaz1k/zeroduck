## Sampled CPU locations in v47

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| equal-none-medium-exact | 44 | Byte lookup 38.6%, Publish 31.8%, Other 13.6%, Byte hash 11.4% | 5407 (36.4%), 5450 (31.8%), 7431 (11.4%), 5402 (4.5%), 16 (2.3%) |
| equal-none-longer-exact | 53 | Other 60.4%, Byte lookup 18.9%, Byte hash 15.1%, Publish 1.9% | 7431 (34.0%), 1648 (13.2%), 5402 (7.5%), 7433 (7.5%), 10152 (7.5%) |
| equal-snappy-longer-group | 185 | Byte lookup 32.4%, Publish 18.4%, Other 15.7%, Byte hash 15.1% | 5450 (16.2%), 5407 (11.9%), 10080 (7.6%), 7431 (7.0%), 10149 (5.9%) |
| equal-snappy-medium-group | 38 | Byte lookup 34.2%, Byte hash 21.1%, Counters 15.8%, Other 13.2% | 10149 (13.2%), 10080 (10.5%), 10119 (7.9%), 1648 (5.3%), 5402 (5.3%) |
| exact-URL-8 | 1,791 | Byte lookup 23.6%, Snappy 22.9%, Reserve and copy 21.4%, Byte hash 16.7% | 5671 (15.3%), 5402 (6.0%), 10127 (3.6%), 8677 (3.1%), 5452 (3.0%) |
| exact-Title-8 | 1,904 | Snappy 39.3%, Byte lookup 19.4%, Byte hash 16.6%, Reserve and copy 11.9% | 5402 (7.7%), 5671 (7.4%), 8677 (4.8%), 9750 (4.8%), 9740 (4.7%) |
| exact-Referer-8 | 1,668 | Snappy 26.4%, Reserve and copy 24.8%, Byte lookup 17.3%, Byte hash 15.6% | 5671 (16.5%), 5402 (6.8%), 8677 (3.8%), 10127 (3.7%), 9740 (3.3%) |
| phrases100 | 4,751 | Byte lookup 29.2%, Snappy 27.9%, Reserve and copy 14.9%, Byte hash 9.2% | 5671 (9.2%), 5429 (6.3%), 5422 (6.0%), 5409 (5.1%), 1306 (3.2%) |
| top100 | 6,622 | Byte lookup 28.3%, Snappy 25.6%, Reserve and copy 16.5%, Byte hash 8.5% | 5671 (11.5%), 5429 (5.6%), 5409 (5.4%), 5422 (4.7%), 8677 (3.2%) |
| report-Q15-100 | 8,668 | Byte lookup 21.3%, Snappy 18.5%, Reserve and copy 10.9%, Inline pair 7.8% | 5671 (7.2%), 11255 (4.8%), 5429 (4.4%), 5409 (4.0%), 5422 (3.6%) |

[Raw samples](long48-v47-profile.csv) · [Checksums](long48-v47-profile.log)
