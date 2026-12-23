## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [blendhelper48-a-load](blendhelper48-a-load.csv) | 1,016 | 77 | 10,322 | 55 | 259,648 | 255,898 | [Before](blendhelper48-a-load-start.txt) · [After](blendhelper48-a-load-end.txt) |
| [blendhelper48-b-load](blendhelper48-b-load.csv) | 385 | 429 | 10,615 | 52 | 261,000 | 257,772 | [Before](blendhelper48-b-load-start.txt) · [After](blendhelper48-b-load-end.txt) |
