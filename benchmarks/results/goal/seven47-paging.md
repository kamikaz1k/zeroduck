## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [seven47-a-load](seven47-a-load.csv) | 419 | 0 | 10,619 | 51 | 242,580 | 237,106 | [Before](seven47-a-load-start.txt) · [After](seven47-a-load-end.txt) |
| [seven47-b-load](seven47-b-load.csv) | 144 | 262 | 11,120 | 49 | 251,859 | 247,634 | [Before](seven47-b-load-start.txt) · [After](seven47-b-load-end.txt) |
