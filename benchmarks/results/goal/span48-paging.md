## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [span48-a-load](span48-a-load.csv) | 43 | 0 | 2,993 | 18 | 80,321 | 78,190 | [Before](span48-a-load-start.txt) · [After](span48-a-load-end.txt) |
| [span48-b-load](span48-b-load.csv) | 18 | 0 | 3,041 | 20 | 76,186 | 76,965 | [Before](span48-b-load-start.txt) · [After](span48-b-load-end.txt) |
