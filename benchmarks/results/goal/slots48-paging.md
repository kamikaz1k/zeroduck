## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [slots48-a-load](slots48-a-load.csv) | 301 | 0 | 4,116 | 42 | 77,384 | 71,353 | [Before](slots48-a-load-start.txt) · [After](slots48-a-load-end.txt) |
| [slots48-b-load](slots48-b-load.csv) | 616 | 49 | 5,206 | 42 | 136,739 | 133,057 | [Before](slots48-b-load-start.txt) · [After](slots48-b-load-end.txt) |
