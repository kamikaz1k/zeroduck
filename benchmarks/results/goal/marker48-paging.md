## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [marker48-a-load](marker48-a-load.csv) | 161 | 0 | 7,349 | 44 | 158,277 | 154,776 | [Before](marker48-a-load-start.txt) · [After](marker48-a-load-end.txt) |
| [marker48-b-load](marker48-b-load.csv) | 68 | 0 | 6,748 | 40 | 136,985 | 132,538 | [Before](marker48-b-load-start.txt) · [After](marker48-b-load-end.txt) |
