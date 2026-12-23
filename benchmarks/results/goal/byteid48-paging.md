## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [byteid48-a-load](byteid48-a-load.csv) | 53 | 0 | 2,287 | 22 | 61,456 | 61,476 | [Before](byteid48-a-load-start.txt) · [After](byteid48-a-load-end.txt) |
| [byteid48-b-load](byteid48-b-load.csv) | 245 | 0 | 2,599 | 21 | 62,723 | 60,560 | [Before](byteid48-b-load-start.txt) · [After](byteid48-b-load-end.txt) |
