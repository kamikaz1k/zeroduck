# Byte key distribution at the first index

At each length, replace two neighboring bytes at every legal position with 4,096 sequential values. Repeat in both byte orders. The rest is a deterministic sequence common to the keys. Each row summarizes the worst of those positions and orders. More occupied initial slots and a lower peak are favorable. The entire byte key still decides equality.

| Length | Cases | Fewest slots v47 | Fewest slots split | Highest peak v47 | Highest peak split |
|---:|---:|---:|---:|---:|---:|
| 16 | 30 | 128 | 128 | 32 | 32 |
| 17 | 32 | 4091 | 4091 | 2 | 2 |
| 31 | 60 | 128 | 128 | 32 | 32 |
| 32 | 62 | 128 | 128 | 32 | 32 |
| 33 | 64 | 4090 | 4091 | 2 | 2 |
| 47 | 92 | 128 | 128 | 32 | 32 |
| 48 | 94 | 128 | 128 | 32 | 32 |
| 49 | 96 | 4089 | 4088 | 2 | 2 |
| 63 | 124 | 128 | 128 | 32 | 32 |
| 64 | 126 | 128 | 128 | 32 | 32 |
| 65 | 128 | 4090 | 4090 | 2 | 2 |
| 95 | 188 | 128 | 128 | 32 | 32 |
| 96 | 190 | 128 | 128 | 32 | 32 |
| 97 | 192 | 4090 | 4090 | 2 | 2 |
| 128 | 254 | 128 | 128 | 32 | 32 |
| 257 | 512 | 4088 | 4088 | 2 | 2 |

[All positions](lanes48-buckets.csv) · [Calculation](../../vm/lanes_report.py) · [Packed reader checks](../../../tests/check_lanes.py)
