# Does key spacing explain the slowdown?

This is a diagnostic after seeing the [original controls](HOLDOUT.md).
It is separate from their scores. Repeat both joins on the same underlying
fact keys, measures, groups, order, NULLs and misses, with 16 uneven files
and the exact same binaries and measurement rules. Change only the encoding
of the signed 64-bit key on both sides. Retain the originals as controls
on this second machine.

- Consecutive keys, spans of 131,072 and 131,073, then stride 65,537.
- Strides 3, 257 and 65,535 with the same offset 17.
- 68,538 distinct pseudorandom values in [0, 2³²), one stable map, tested
  sorted by original key and again in generation order. Include all missing
  keys in the mapping to prevent accidental matches.

These 18 trials of SQL and layout each get 12 rounds per engine on one
fresh hosted ARM64 machine. Independent integer aggregation must agree
with the original 988,477 matched rows and all 24 groups for each layout.
Report all three engines separately. Compare random mappings with regular
strides before describing any result as typical of sparse joins. A timing
alone cannot identify hash collisions, cache misses or branch mispredictions.
