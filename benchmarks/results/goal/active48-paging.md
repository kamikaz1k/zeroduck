## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [active48-a-load](active48-a-load.csv) | 166 | 0 | 2,446 | 24 | 59,107 | 56,596 | [Before](active48-a-load-start.txt) · [After](active48-a-load-end.txt) |
| [active48-b-load](active48-b-load.csv) | 88 | 0 | 3,004 | 21 | 73,396 | 71,201 | [Before](active48-b-load-start.txt) · [After](active48-b-load-end.txt) |
