# Initial byte-key probe positions

Each case places 4,096 distinct two-byte counters in an otherwise common key. The four-byte test repeats the counter. The eight-byte test combines both orders twice. Every fitting position at 19 lengths from 16 through 257 bytes is included in both byte orders. A bucket is the first slot a key would check. The readers still compare complete values.

The long-key branch control has the same result as v47. The next reader changes the final shift from 8 to 16. The last also changes the block shift from 29 to 32. The two-byte baseline agrees with the [previous study](lanes48-buckets.md) in all 2,244 shared cases.

| Bytes | Reader | Cases | Minimum occupied | Peak per slot | Cases over four in a slot |
|---:|---|---:|---:|---:|---:|
| 2 | v47 | 2,390 | 128 | 32 | 48 |
| 2 | fold-long | 2,390 | 4,026 | 3 | 0 |
| 2 | fold-wide | 2,390 | 3,873 | 4 | 0 |
| 4 | v47 | 2,314 | 4,088 | 3 | 0 |
| 4 | fold-long | 2,314 | 4,081 | 3 | 0 |
| 4 | fold-wide | 2,314 | 3,815 | 4 | 0 |
| 8 | v47 | 2,162 | 4,088 | 3 | 0 |
| 8 | fold-long | 2,162 | 4,087 | 2 | 0 |
| 8 | fold-wide | 2,162 | 3,941 | 4 | 0 |

## All two-byte positions by key size

| Key bytes | Minimum v47 | Minimum long | Minimum wide | Peak v47 | Peak long | Peak wide |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 128 | 4028 | 3875 | 32 | 2 | 3 |
| 17 | 4091 | 4092 | 3956 | 2 | 2 | 4 |
| 23 | 128 | 4088 | 3950 | 32 | 2 | 4 |
| 24 | 128 | 4029 | 3946 | 32 | 2 | 3 |
| 29 | 128 | 4029 | 3910 | 32 | 2 | 3 |
| 31 | 128 | 4029 | 3874 | 32 | 2 | 4 |
| 32 | 128 | 4027 | 3913 | 32 | 2 | 4 |
| 33 | 4090 | 4092 | 3958 | 2 | 2 | 3 |
| 47 | 128 | 4029 | 3920 | 32 | 2 | 3 |
| 48 | 128 | 4027 | 3936 | 32 | 3 | 4 |
| 49 | 4089 | 4089 | 3958 | 2 | 2 | 4 |
| 63 | 128 | 4028 | 3873 | 32 | 2 | 4 |
| 64 | 128 | 4028 | 3908 | 32 | 2 | 4 |
| 65 | 4090 | 4089 | 3963 | 2 | 2 | 3 |
| 95 | 128 | 4029 | 3921 | 32 | 2 | 3 |
| 96 | 128 | 4026 | 3936 | 32 | 2 | 3 |
| 97 | 4090 | 4090 | 3966 | 2 | 2 | 3 |
| 128 | 128 | 4031 | 3939 | 32 | 2 | 4 |
| 257 | 4088 | 4089 | 3955 | 2 | 2 | 3 |

[All measurements](fold48-buckets.csv) · [Independent calculation](../../vm/fold_report.py) · [Instruction checks](../../../tests/check_fold.py)
