# First slot after two checksum lanes

For each set of 4,096 different byte keys the hardware path takes the first eight bytes in every block through CRC32 and the second through CRC32C. The low 22 bits of their XOR choose a starting slot. Five further bits and the length supply a tag. These checks use structured counters and repeated blocks in both byte orders across 19 lengths. Both proposed loop schedules have identical output. See the [original test](fold48-buckets.md) for the two scalar controls.

| Changed bytes | Reader | Cases | Fewest slots in use | Largest load in one slot | Cases above four |
|---:|---|---:|---:|---:|---:|
| 2 | v47 | 2,390 | 128 | 32 | 48 |
| 2 | fold-long | 2,390 | 4,026 | 3 | 0 |
| 2 | stripe-dual | 2,390 | 4,096 | 1 | 0 |
| 4 | v47 | 2,314 | 4,088 | 3 | 0 |
| 4 | fold-long | 2,314 | 4,081 | 3 | 0 |
| 4 | stripe-dual | 2,314 | 2,048 | 2 | 0 |
| 8 | v47 | 2,162 | 4,088 | 3 | 0 |
| 8 | fold-long | 2,162 | 4,087 | 2 | 0 |
| 8 | stripe-dual | 2,162 | 1,024 | 4 | 0 |

After including the tag, 0 of 6,866 checksum cases still have at least one duplicate slot and tag combination. A match always requires complete byte equality. This distribution test does not measure elapsed time.

[All positions](stripe48-buckets.csv) · [Independent calculations](../../vm/stripe_report.py) · [Packed checks](../../../tests/check_stripe.py)
