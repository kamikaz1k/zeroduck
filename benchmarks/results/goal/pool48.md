# Reusing small decoder ranges across unrelated requests

300 requests with answers checked against DuckDB 2.0.1 and the [archived digests](alternate47.log). Each reader executes the same ten requests 3 times in a single process. The sequence includes consecutive DISTINCT on original URL and title, exact IP and campaign counts, and serial and parallel prefix and substring filters. No timing uses these diagnostic requests.

Every used private mapping is erased except the first 0, 1 or 4 MiB at each of the three decoder offsets. “Dirty” fills the retained bytes with 0xff between requests. Checkout and cleanup traps both exited with no acknowledgement. Two additional serial requests succeeded under a 4 GiB address-space limit that prevented reservation of the 5,248 MiB pool. The [reservation checks](pool48-private-reserve.log) exercise both one large reservation and the eight individual worker mappings. The partial control forces failure after three successful reservations. The [fork checks](pool48-fork.log) cover inherited address space, a private directory reset and fallback after either advice call is refused. The address map was stable at each acknowledgement with no remaining input mappings. Virtual address space and resident memory are reported separately.

| Reader | Cap MiB | Added virtual MiB | Peak idle RSS MiB | Minor faults per list | Major faults per list |
|---|---:|---:|---:|---:|---:|
| channel-hard | 0 | 0.0 | 0.06 | 379,013 | 0 |
| channel-reset | 0 | 5,248.0 | 0.06 | 379,203 | 0 |
| channel-brief | 24 | 5,248.0 | 17.77 | 359,799 | 0 |
| channel-pool | 96 | 5,248.0 | 24.91 | 356,091 | 0 |
| channel-nomap | 0 | 0.0 | 0.06 | 379,103 | 0 |
| channel-partial | 0 | 0.0 | 0.06 | 379,501 | 0 |
| channel-poolnowipe | 0 | 0.0 | 0.06 | 379,327 | 0 |
| channel-poolnohide | 0 | 0.0 | 0.06 | 379,415 | 0 |
| channel-limited | 12 | 5,248.0 | 3.95 | 375,018 | 0 |
| channel-dirty | 96 | 5,248.0 | 96.06 | 356,370 | 0 |

Minor faults cover the [children waited for by the coordinator](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). The coordinator’s own discard and poison writes are outside this count. Both columns use the median of per-list totals.

| Position | Field | Unmap | Reset | Brief | Pool | Pool minus reset |
|---:|---|---:|---:|---:|---:|---:|
| 1 | original | 105,293 | 105,280 | 101,228 | 100,215 | -5,163 |
| 2 | original | 105,310 | 105,353 | 101,174 | 100,060 | -5,253 |
| 3 | ip | 8,065 | 7,810 | 6,216 | 6,242 | -1,694 |
| 4 | referer-serial | 3,472 | 3,465 | 2,924 | 2,869 | -596 |
| 5 | referer | 7,700 | 7,706 | 7,753 | 7,729 | +23 |
| 6 | prefix | 6,355 | 6,471 | 6,205 | 6,458 | -168 |
| 7 | campaign | 1,814 | 1,829 | 1,696 | 1,710 | -127 |
| 8 | titles | 69,722 | 69,675 | 65,588 | 65,101 | -4,574 |
| 9 | titles | 69,648 | 69,638 | 65,586 | 65,090 | -4,550 |
| 10 | prefix-serial | 1,763 | 1,761 | 994 | 818 | -943 |

[Measurements](pool48-private-check.csv) · [Inputs and checks](pool48-private-check.err) · [Script](../../vm/pool_check.sh) · [Packed checks](../../../tests/check_pool.py)
