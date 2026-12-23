## Sampled CPU locations in v33

These are shares of interrupted instructions across the entire process tree. Kernel time can be attributed to the instruction following a fault. The samples are separate from the latency trials. Small counts are noisy.

| Query | Samples | Largest shares | Five most frequent instruction numbers |
|---|---:|---|---|
| taxi | 103 | Integer reduction 68.0%, IDs 21.4%, Other 5.8%, Snappy 4.9% | 1710 (19.4%), 1708 (10.7%), 6884 (10.7%), 1726 (8.7%), 1723 (6.8%) |
| regions | 1 | Snappy 100.0% | 1271 (100.0%) |
| lineitem | 648 | Snappy 56.2%, Integer reduction 41.4%, Other 1.5%, IDs 0.9% | 1261 (16.0%), 1710 (14.4%), 6880 (12.3%), 1723 (6.5%), 1296 (5.4%) |
| adcount | 6 | Other 83.3%, IDs 16.7% | 2227 (33.3%), 76 (16.7%), 2224 (16.7%), 8538 (16.7%), 9276 (16.7%) |
| URL | 325 | Snappy 79.7%, Other 11.7%, Byte spans 8.6% | 774 (21.2%), 8698 (11.7%), 8696 (7.7%), 8677 (6.8%), 8686 (5.5%) |
| Title | 442 | Snappy 86.7%, Byte spans 8.1%, Other 5.2% | 8698 (17.0%), 774 (13.6%), 8696 (10.4%), 8677 (9.0%), 8686 (7.0%) |
| original37 | 122 | Snappy 22.1%, Byte lookup 17.2%, Reserve and copy 14.8%, Byte hash 11.5% | 5450 (10.7%), 774 (9.0%), 5671 (9.0%), 5682 (4.9%), 5693 (4.1%) |
| original38 | 42 | Byte lookup 31.0%, Publish 16.7%, Snappy 11.9%, Byte hash 11.9% | 5450 (16.7%), 5429 (11.9%), 5407 (9.5%), 5679 (7.1%), 8989 (4.8%) |
| users100 | 4,587 | Integer set 91.8%, IDs 4.3%, Snappy 2.6%, Other 1.3% | 5861 (22.9%), 5850 (21.4%), 5854 (13.2%), 5864 (10.6%), 5853 (6.3%) |
| phrases100 | 4,971 | Byte lookup 40.1%, Snappy 17.6%, Reserve and copy 12.8%, Byte hash 8.1% | 5671 (10.0%), 5429 (8.5%), 5409 (7.0%), 5422 (5.4%), 5412 (5.1%) |
| top100 | 4,048 | Byte lookup 38.6%, Snappy 17.0%, Reserve and copy 12.2%, Counters 8.5% | 5429 (9.0%), 5671 (8.6%), 5409 (6.3%), 5422 (6.2%), 5412 (5.7%) |
| google100 | 15,976 | Snappy 56.4%, Contains 36.0%, Other 5.0%, Byte spans 2.2% | 4806 (19.5%), 8708 (16.0%), 774 (11.3%), 4808 (9.1%), 8686 (5.0%) |
| URL-dense-SNAPPY-group | 857 | Byte lookup 29.6%, Reserve and copy 18.1%, Snappy 17.9%, Byte hash 11.7% | 5671 (13.3%), 5429 (8.9%), 774 (5.8%), 5409 (5.3%), 5450 (4.6%) |
| Title-dense-SNAPPY-group | 850 | Byte lookup 30.1%, Snappy 23.8%, Byte hash 16.6%, Reserve and copy 10.6% | 5429 (8.9%), 5671 (6.9%), 5679 (4.8%), 5409 (4.7%), 8989 (4.4%) |
| many-dense-NONE-group | 769 | Byte lookup 62.2%, Counters 15.2%, Byte hash 7.2%, Publish 4.4% | 5422 (21.6%), 8987 (7.4%), 8989 (4.9%), 5713 (4.8%), 5450 (3.9%) |

[Raw samples](v33-profile.csv) · [Checksums](v33-profile.log)
