## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [share48-a-load](share48-a-load.csv) | 756 | 408 | 5,836 | 40 | 127,105 | 125,288 | [Before](share48-a-load-start.txt) · [After](share48-a-load-end.txt) |
| [share48-b-load](share48-b-load.csv) | 233 | 10 | 5,800 | 38 | 114,189 | 112,803 | [Before](share48-b-load-start.txt) · [After](share48-b-load-end.txt) |
