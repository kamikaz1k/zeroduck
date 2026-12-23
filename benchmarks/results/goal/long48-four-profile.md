## Sampled CPU locations in compare-lines

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| equal-none-border-exact | 7 | Byte batch 28.6%, Byte lookup 14.3%, Other 14.3%, Byte spans 14.3% | 6156 (14.3%), 7431 (14.3%), 10054 (14.3%), 10066 (14.3%), 10532 (14.3%) |
| equal-none-longer-exact | 41 | Other 46.3%, Byte hash 34.1%, Byte lookup 14.6%, Reserve and copy 2.4% | 7431 (26.8%), 7433 (9.8%), 10129 (9.8%), 1648 (7.3%), 10127 (7.3%) |
| equal-snappy-longer-group | 68 | Other 35.3%, Byte lookup 22.1%, Byte hash 20.6%, Snappy 5.9% | 7431 (20.6%), 10127 (8.8%), 1648 (7.4%), 5402 (5.9%), 7433 (4.4%) |
| equal-snappy-medium-group | 16 | Counters 43.8%, Byte lookup 18.8%, Reserve and copy 18.8%, Other 12.5% | 5578 (18.8%), 10066 (12.5%), 10076 (12.5%), 1648 (6.2%), 5404 (6.2%) |
| exact-URL-8 | 1,582 | Reserve and copy 23.3%, Snappy 21.7%, Byte lookup 21.5%, Byte hash 17.4% | 5671 (15.5%), 5402 (6.4%), 10127 (4.0%), 8677 (3.4%), 10129 (3.3%) |
| exact-Title-8 | 1,767 | Snappy 40.6%, Byte hash 17.9%, Byte lookup 17.1%, Reserve and copy 13.8% | 5671 (9.2%), 5402 (7.2%), 8677 (5.6%), 9740 (5.4%), 8696 (5.2%) |
| exact-Referer-8 | 1,684 | Snappy 26.7%, Reserve and copy 24.8%, Byte lookup 19.4%, Byte hash 16.4% | 5671 (17.6%), 5402 (7.1%), 8677 (3.7%), 8696 (3.6%), 10127 (3.5%) |
| phrases100 | 5,130 | Byte lookup 28.6%, Snappy 28.3%, Reserve and copy 16.2%, Byte hash 9.5% | 5671 (11.2%), 5429 (5.9%), 5409 (5.1%), 5422 (4.6%), 5402 (3.0%) |
| top100 | 5,535 | Byte lookup 27.6%, Snappy 26.7%, Reserve and copy 15.6%, Byte hash 8.3% | 5671 (10.5%), 5429 (5.6%), 5409 (5.3%), 5422 (4.5%), 1306 (3.2%) |
| report-Q15-100 | 7,222 | Byte lookup 21.3%, Snappy 19.9%, Reserve and copy 9.4%, Inline pair 7.9% | 5671 (5.8%), 11255 (4.7%), 5429 (4.4%), 5409 (4.3%), 5422 (3.3%) |

[Raw samples](long48-four-profile.csv) · [Checksums](long48-four-profile.log)
