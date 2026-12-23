## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [window48-a-load](window48-a-load.csv) | 201 | 0 | 8,250 | 50 | 158,810 | 153,514 | [Before](window48-a-load-start.txt) · [After](window48-a-load-end.txt) |
| [window48-b-load](window48-b-load.csv) | 153 | 572 | 7,504 | 53 | 206,144 | 203,738 | [Before](window48-b-load-start.txt) · [After](window48-b-load-end.txt) |
