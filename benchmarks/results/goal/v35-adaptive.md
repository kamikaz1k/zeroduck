## Sampled CPU locations in v35

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| top100 | 3,761 | Byte lookup 40.3%, Snappy 16.8%, Byte spans 8.9%, Reserve and copy 8.6% | 5429 (9.9%), 5422 (7.3%), 5412 (6.1%), 5409 (5.6%), 5671 (5.1%) |
| adaptive-SearchPhrase-100 | 3,625 | Snappy 35.5%, Byte hash 17.1%, Byte spans 14.9%, Other 12.4% | 5396 (5.6%), 5679 (4.2%), 1306 (4.1%), 8677 (3.9%), 8696 (3.7%) |
| exact-SearchPhrase-100 | 3,537 | Byte lookup 38.7%, Snappy 18.2%, Reserve and copy 13.7%, Byte spans 8.4% | 5429 (10.7%), 5671 (9.7%), 5412 (7.7%), 5422 (6.2%), 5409 (6.1%) |
| exact-Title-8 | 2,534 | Byte lookup 31.2%, Snappy 25.3%, Byte hash 16.8%, Reserve and copy 15.8% | 5671 (13.8%), 5429 (7.7%), 5679 (5.7%), 8989 (5.6%), 5682 (5.3%) |
| exact-MobilePhoneModel-100 | 42 | IDs 50.0%, Other 33.3%, Snappy 14.3%, Byte spans 2.4% | 9609 (16.7%), 9590 (11.9%), 1257 (7.1%), 2631 (7.1%), 250 (4.8%) |

[Raw samples](v35-adaptive.csv) · [Checksums](v35-adaptive.log)
