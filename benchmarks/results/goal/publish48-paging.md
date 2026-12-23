## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [publish48-a-load](publish48-a-load.csv) | 59 | 0 | 7,104 | 47 | 153,252 | 150,220 | [Before](publish48-a-load-start.txt) · [After](publish48-a-load-end.txt) |
| [publish48-b-load](publish48-b-load.csv) | 29 | 0 | 6,654 | 45 | 158,871 | 156,565 | [Before](publish48-b-load-start.txt) · [After](publish48-b-load-end.txt) |
