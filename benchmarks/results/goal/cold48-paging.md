## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [cold48-a-load](cold48-a-load.csv) | 4 | 0 | 16,992 | 10 | 42,495 | 44,102 | [Before](cold48-a-load-start.txt) · [After](cold48-a-load-end.txt) |
| [cold48-b-load](cold48-b-load.csv) | 27 | 0 | 22,946 | 11 | 63,278 | 61,949 | [Before](cold48-b-load-start.txt) · [After](cold48-b-load-end.txt) |
