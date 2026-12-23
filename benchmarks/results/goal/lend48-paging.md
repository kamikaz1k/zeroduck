## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [lend48-a-load](lend48-a-load.csv) | 88 | 0 | 5,507 | 41 | 130,218 | 125,673 | [Before](lend48-a-load-start.txt) · [After](lend48-a-load-end.txt) |
| [lend48-b-load](lend48-b-load.csv) | 501 | 228 | 6,164 | 32 | 153,614 | 152,640 | [Before](lend48-b-load-start.txt) · [After](lend48-b-load-end.txt) |
