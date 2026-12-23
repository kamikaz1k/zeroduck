## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [claim48-a-load](claim48-a-load.csv) | 78 | 63 | 6,060 | 29 | 140,832 | 135,920 | [Before](claim48-a-load-start.txt) · [After](claim48-a-load-end.txt) |
| [claim48-b-load](claim48-b-load.csv) | 101 | 0 | 4,977 | 24 | 122,438 | 123,478 | [Before](claim48-b-load-start.txt) · [After](claim48-b-load-end.txt) |
