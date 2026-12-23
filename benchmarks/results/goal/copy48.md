# Neighboring Snappy commands in two ClickBench shards

First complete pages through at least 2 MiB of decoded bytes, or the first row group if smaller. Each page begins a new sample. Each decoded size was checked independently with Arrow.

A candidate command is a short literal or a nonoverlapping one- or two-byte copy. These counts include short page tails where a runtime guard can choose the scalar path. Numeric columns provide controls. The percentages use all adjacent candidate pairs, including literals. Consecutive pairs can overlap.

| Shard | Field | Pairs | Both ≤ 16 B | Either > 32 B | Two COPY_2 | Same distance COPY_2 | Needs previous | Only extra lanes | Logical B / 64 B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | URL | 154,497 | 59.92% | 19.39% | 28.08% | 3.77% | 2.58% | 4.70% | 13.7 |
| 0 | Title | 267,340 | 85.83% | 7.90% | 26.55% | 4.54% | 0.26% | 2.27% | 8.7 |
| 0 | SearchPhrase | 213,309 | 95.86% | 0.55% | 14.21% | 0.01% | 0.51% | 5.48% | 5.1 |
| 0 | OriginalURL | 73,693 | 77.66% | 11.55% | 19.55% | 0.83% | 1.01% | 7.16% | 9.3 |
| 0 | Referer | 187,192 | 71.89% | 13.74% | 22.68% | 3.72% | 2.06% | 3.59% | 11.5 |
| 0 | UserID | 3,755 | 67.83% | 9.88% | 4.95% | 0.00% | 1.68% | 1.68% | 10.0 |
| 0 | SearchEngineID | 26,229 | 99.93% | 0.00% | 8.40% | 0.00% | 1.06% | 8.39% | 4.3 |
| 99 | URL | 164,528 | 72.96% | 13.85% | 25.84% | 7.44% | 0.58% | 2.39% | 12.6 |
| 99 | Title | 230,228 | 81.60% | 11.20% | 28.53% | 4.86% | 0.43% | 2.11% | 9.7 |
| 99 | SearchPhrase | 284,365 | 95.00% | 1.68% | 16.98% | 0.41% | 0.47% | 4.06% | 5.4 |
| 99 | OriginalURL | 76,451 | 79.48% | 10.19% | 19.86% | 2.97% | 1.22% | 6.80% | 10.1 |
| 99 | Referer | 184,559 | 73.53% | 14.42% | 22.57% | 2.63% | 0.96% | 2.34% | 11.1 |
| 99 | UserID | 1,522 | 89.75% | 1.97% | 5.85% | 0.00% | 4.99% | 0.20% | 7.7 |
| 99 | SearchEngineID | 17,492 | 99.85% | 0.00% | 6.93% | 0.00% | 0.51% | 6.28% | 4.3 |

Needs previous means the logical source overlaps the preceding output. Only extra lanes means that a 64-byte source window reaches the previous output but its logical portion does not. These are address relationships, not measured memory stalls. A distance repeat is a subset of two consecutive COPY_2 commands. They can have different lengths.
