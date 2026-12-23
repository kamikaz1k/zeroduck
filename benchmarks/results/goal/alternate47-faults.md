## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [alternate47-fault](alternate47-fault.csv) · [Reader checksums](alternate47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| check-pages | v47 | 130,920 | 0 | 195 | 0.00 |
| check-pages | control-copy | 131,030 | 0 | 210 | 0.00 |
| check-pages | stream-direct | 130,942 | 0 | 375 | 0.00 |
| check-pages | direct-index | 130,994 | 0 | 235 | 0.00 |
| check-original | v47 | 105,414 | 0 | 185 | 0.00 |
| check-original | control-copy | 105,390 | 0 | 370 | 0.00 |
| check-original | stream-direct | 105,415 | 0 | 245 | 0.00 |
| check-original | direct-index | 105,378 | 0 | 185 | 0.00 |
| check-titles | v47 | 69,777 | 0 | 95 | 0.00 |
| check-titles | control-copy | 69,786 | 0 | 100 | 0.00 |
| check-titles | stream-direct | 69,799 | 0 | 100 | 0.00 |
| check-titles | direct-index | 69,782 | 0 | 105 | 0.00 |
| check-minor | v47 | 12,804 | 0 | 15 | 0.00 |
| check-minor | control-copy | 12,807 | 0 | 15 | 0.00 |
| check-minor | stream-direct | 12,830 | 0 | 15 | 0.00 |
| check-minor | direct-index | 12,813 | 0 | 5 | 0.00 |
| check-country | v47 | 11,908 | 0 | 20 | 0.00 |
| check-country | control-copy | 11,871 | 0 | 55 | 0.00 |
| check-country | stream-direct | 11,906 | 0 | 45 | 0.00 |
| check-country | direct-index | 11,892 | 0 | 45 | 0.00 |
| check-visitors | v47 | 108,516 | 0 | 135 | 0.00 |
| check-visitors | control-copy | 108,513 | 0 | 145 | 0.00 |
| check-visitors | stream-direct | 108,504 | 0 | 150 | 0.00 |
| check-visitors | direct-index | 102,366 | 0 | 180 | 0.00 |
| check-campaign | v47 | 1,942 | 0 | 0 | 0.00 |
| check-campaign | control-copy | 1,931 | 0 | 0 | 0.00 |
| check-campaign | stream-direct | 1,937 | 0 | 0 | 0.00 |
| check-campaign | direct-index | 1,933 | 0 | 0 | 0.00 |
| check-language | v47 | 25,587 | 0 | 40 | 0.00 |
| check-language | control-copy | 25,667 | 0 | 35 | 0.00 |
| check-language | stream-direct | 25,649 | 0 | 40 | 0.00 |
| check-language | direct-index | 22,582 | 0 | 25 | 0.00 |
| check-agent | v47 | 21,947 | 0 | 25 | 0.00 |
| check-agent | control-copy | 22,240 | 0 | 35 | 0.00 |
| check-agent | stream-direct | 22,186 | 0 | 40 | 0.00 |
| check-agent | direct-index | 20,386 | 0 | 35 | 0.00 |
| check-prefix | v47 | 6,552 | 0 | 10 | 0.00 |
| check-prefix | control-copy | 6,574 | 0 | 10 | 0.00 |
| check-prefix | stream-direct | 6,498 | 0 | 10 | 0.00 |
| check-prefix | direct-index | 6,666 | 0 | 10 | 0.00 |
| check-referer | v47 | 7,822 | 0 | 25 | 0.00 |
| check-referer | control-copy | 7,776 | 0 | 25 | 0.00 |
| check-referer | stream-direct | 7,815 | 0 | 10 | 0.00 |
| check-referer | direct-index | 7,820 | 0 | 15 | 0.00 |

6 measured runs per cell.

