## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [seal47-a-load](seal47-a-load.csv) | 115 | 0 | 2,257 | 11 | 45,290 | 46,209 | [Before](seal47-a-load-start.txt) · [After](seal47-a-load-end.txt) |
| [seal47-b-load](seal47-b-load.csv) | 107 | 0 | 2,415 | 10 | 57,236 | 57,443 | [Before](seal47-b-load-start.txt) · [After](seal47-b-load-end.txt) |
