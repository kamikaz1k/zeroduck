## Sampled CPU locations in page-compared

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| equal-none-border-exact | 1 | Byte hash 100.0% | 10127 (100.0%) |
| equal-none-longer-exact | 47 | Other 44.7%, Byte hash 27.7%, Byte lookup 10.6%, Publish 8.5% | 7431 (29.8%), 5402 (14.9%), 5452 (8.5%), 10127 (8.5%), 1648 (6.4%) |
| equal-snappy-longer-group | 98 | Byte lookup 31.6%, Other 29.6%, Byte hash 13.3%, Snappy 9.2% | 7431 (13.3%), 10153 (11.2%), 1648 (5.1%), 5402 (5.1%), 7433 (5.1%) |
| equal-snappy-medium-group | 11 | Byte hash 36.4%, Counters 18.2%, Byte lookup 18.2%, Snappy 9.1% | 5402 (18.2%), 1257 (9.1%), 1648 (9.1%), 10066 (9.1%), 10076 (9.1%) |
| exact-URL-8 | 1,564 | Snappy 23.7%, Byte lookup 22.1%, Reserve and copy 21.4%, Byte hash 18.0% | 5671 (13.4%), 5402 (6.9%), 10129 (3.6%), 5429 (3.5%), 8677 (3.3%) |
| exact-Title-8 | 1,749 | Snappy 39.9%, Byte hash 17.3%, Byte lookup 16.5%, Reserve and copy 14.7% | 5671 (9.2%), 5402 (7.5%), 8677 (5.8%), 9740 (5.0%), 8696 (4.7%) |
| exact-Referer-8 | 1,579 | Snappy 28.8%, Reserve and copy 21.8%, Byte lookup 18.9%, Byte hash 17.5% | 5671 (13.2%), 5402 (6.8%), 10127 (4.5%), 9740 (4.2%), 8677 (3.8%) |
| phrases100 | 5,250 | Byte lookup 28.8%, Snappy 27.7%, Reserve and copy 15.0%, Byte hash 8.9% | 5671 (9.4%), 5409 (5.7%), 5429 (5.6%), 5422 (4.9%), 1306 (3.3%) |
| top100 | 4,675 | Snappy 27.5%, Byte lookup 27.3%, Reserve and copy 13.2%, Byte hash 9.4% | 5671 (7.4%), 5429 (5.7%), 5422 (5.3%), 5409 (4.9%), 1306 (3.2%) |
| report-Q15-100 | 7,826 | Byte lookup 20.3%, Snappy 18.8%, Reserve and copy 10.3%, Inline pair 7.8% | 5671 (6.3%), 11255 (4.8%), 5409 (3.9%), 5429 (3.9%), 5422 (3.8%) |

[Raw samples](long48-two-profile.csv) · [Checksums](long48-two-profile.log)
