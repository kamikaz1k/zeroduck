# Sharing a fragment of a distinct byte key

Separate scans of ClickBench shards 0, 50, 92 and 99. Each scan takes distinct, nonempty, non-null byte keys in first-occurrence order. The current stride is the larger of 32 and the header plus payload rounded up to eight bytes. A reference costs eight bytes inside that stride. No cost is charged for finding a match, tracking shared fragments, following a reference or comparing a key. Savings are optimistic storage estimates, not measured query speeds. The comparison excludes the fixed index, unfilled allocation tails and the rest of the query.

Each row uses one fragment size on one side of the key. A preceding key can supply a match only if it directly precedes this key in the distinct stream. Any earlier key assumes free access to all previous keys in the same shard. Multiworker insertion order can change adjacency. The flexible estimate uses the largest matching width per key on that side, with no extra tag cost. Matching sets are nested, so only the incremental savings at each larger width are added.

| Field | Side | Distinct keys | Arena MiB | Best fixed previous | Best fixed earlier | Flexible previous | Flexible earlier |
|---|---|---:|---:|---:|---:|---:|---:|
| SearchPhrase | prefix | 290,816 | 24.1 | 0.50% at 32 B | 5.41% at 16 B | 0.84% | 9.31% |
| SearchPhrase | suffix | 290,816 | 24.1 | 0.01% at 16 B | 2.48% at 16 B | 0.01% | 3.43% |
| OriginalURL | prefix | 568,274 | 313.2 | 4.23% at 64 B | 7.37% at 64 B | 7.74% | 14.51% |
| OriginalURL | suffix | 568,274 | 313.2 | 0.07% at 128 B | 1.54% at 128 B | 0.12% | 3.24% |
| Title | prefix | 580,992 | 85.6 | 1.16% at 32 B | 7.15% at 32 B | 2.83% | 14.85% |
| Title | suffix | 580,992 | 85.6 | 0.00% at 16 B | 3.20% at 32 B | 0.01% | 6.27% |
| URL | prefix | 1,208,913 | 281.4 | 4.57% at 32 B | 8.55% at 32 B | 9.78% | 18.62% |
| URL | suffix | 1,208,913 | 281.4 | 0.01% at 128 B | 1.09% at 16 B | 0.01% | 2.78% |
| Referer | prefix | 1,031,050 | 152.0 | 4.59% at 32 B | 13.17% at 32 B | 8.00% | 19.80% |
| Referer | suffix | 1,031,050 | 152.0 | 0.00% at 64 B | 1.09% at 16 B | 0.01% | 2.02% |

[Per-shard data](fragments48.csv) · [Method and scalar checks](../../vm/key_fragments.py)
