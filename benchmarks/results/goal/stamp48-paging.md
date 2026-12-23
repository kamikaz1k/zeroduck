## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [stamp48-a-load](stamp48-a-load.csv) | 26 | 0 | 6,209 | 47 | 178,890 | 176,055 | [Before](stamp48-a-load-start.txt) · [After](stamp48-a-load-end.txt) |
| [stamp48-b-load](stamp48-b-load.csv) | 85 | 634 | 6,333 | 47 | 182,019 | 178,330 | [Before](stamp48-b-load-start.txt) · [After](stamp48-b-load-end.txt) |
