## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [counter48-fault](counter48-fault.csv) · [Reader checksums](counter48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q15-8 | v47 | 58,536 | 0 | 190 | 0.00 |
| report-Q15-8 | counter-wide | 58,266 | 0 | 245 | 0.00 |
| report-Q15-8 | counter-half | 58,678 | 0 | 150 | 0.00 |
| report-Q15-8 | counter-two | 58,700 | 0 | 140 | 0.00 |
| report-Q15-100 | v47 | 231,048 | 0 | 1,015 | 0.00 |
| report-Q15-100 | counter-wide | 230,986 | 0 | 1,550 | 0.00 |
| report-Q15-100 | counter-half | 231,013 | 0 | 820 | 0.00 |
| report-Q15-100 | counter-two | 230,840 | 0 | 690 | 0.00 |
| check-minor | v47 | 12,837 | 0 | 70 | 0.00 |
| check-minor | counter-wide | 12,770 | 0 | 50 | 0.00 |
| check-minor | counter-half | 12,814 | 0 | 35 | 0.00 |
| check-minor | counter-two | 12,785 | 0 | 60 | 0.00 |
| check-country | v47 | 11,804 | 0 | 25 | 0.00 |
| check-country | counter-wide | 11,885 | 0 | 25 | 0.00 |
| check-country | counter-half | 11,878 | 0 | 25 | 0.00 |
| check-country | counter-two | 11,873 | 0 | 25 | 0.00 |
| check-pages | v47 | 130,956 | 0 | 700 | 0.00 |
| check-pages | counter-wide | 131,039 | 0 | 280 | 0.00 |
| check-pages | counter-half | 131,154 | 0 | 515 | 0.00 |
| check-pages | counter-two | 131,032 | 0 | 245 | 0.00 |
| mix-high | v47 | 21,703 | 0 | 105 | 0.00 |
| mix-high | counter-wide | 21,767 | 0 | 90 | 0.00 |
| mix-high | counter-half | 21,715 | 0 | 75 | 0.00 |
| mix-high | counter-two | 21,754 | 0 | 75 | 0.00 |
| mix-low | v47 | 21,646 | 0 | 60 | 0.00 |
| mix-low | counter-wide | 21,732 | 0 | 70 | 0.00 |
| mix-low | counter-half | 21,668 | 0 | 55 | 0.00 |
| mix-low | counter-two | 21,746 | 0 | 55 | 0.00 |
| composite-one | v47 | 11,792 | 0 | 110 | 0.00 |
| composite-one | counter-wide | 11,810 | 0 | 30 | 0.00 |
| composite-one | counter-half | 11,687 | 0 | 20 | 0.00 |
| composite-one | counter-two | 11,783 | 0 | 40 | 0.00 |
| composite-sparse | v47 | 9,091 | 0 | 15 | 0.00 |
| composite-sparse | counter-wide | 9,037 | 0 | 15 | 0.00 |
| composite-sparse | counter-half | 8,976 | 0 | 15 | 0.00 |
| composite-sparse | counter-two | 9,176 | 0 | 15 | 0.00 |
| composite-wide | v47 | 30,230 | 0 | 95 | 0.00 |
| composite-wide | counter-wide | 30,353 | 0 | 95 | 0.00 |
| composite-wide | counter-half | 30,325 | 0 | 125 | 0.00 |
| composite-wide | counter-two | 30,430 | 0 | 80 | 0.00 |
| composite-hot | v47 | 1,468 | 0 | 0 | 0.00 |
| composite-hot | counter-wide | 1,534 | 0 | 0 | 0.00 |
| composite-hot | counter-half | 1,478 | 0 | 0 | 0.00 |
| composite-hot | counter-two | 1,514 | 0 | 0 | 0.00 |

4 measured runs per cell.

