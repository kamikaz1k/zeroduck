## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [long48-fault](long48-fault.csv) · [Reader checksums](long48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,696 | 0 | 280 | 0.00 |
| phrases100 | page-compared | 193,703 | 0 | 235 | 0.00 |
| phrases100 | compare-lines | 193,708 | 0 | 310 | 0.00 |
| top100 | v47 | 193,825 | 0 | 325 | 0.00 |
| top100 | page-compared | 193,790 | 0 | 250 | 0.00 |
| top100 | compare-lines | 193,830 | 0 | 285 | 0.00 |
| report-Q14-100 | v47 | 272,484 | 0 | 315 | 0.00 |
| report-Q14-100 | page-compared | 272,442 | 0 | 310 | 0.00 |
| report-Q14-100 | compare-lines | 272,460 | 0 | 670 | 0.00 |
| report-Q15-100 | v47 | 231,018 | 0 | 320 | 0.00 |
| report-Q15-100 | page-compared | 231,000 | 0 | 370 | 0.00 |
| report-Q15-100 | compare-lines | 230,906 | 0 | 360 | 0.00 |
| exact-Title-8 | v47 | 90,556 | 0 | 155 | 0.00 |
| exact-Title-8 | page-compared | 90,560 | 0 | 135 | 0.00 |
| exact-Title-8 | compare-lines | 90,583 | 0 | 145 | 0.00 |
| exact-URL-8 | v47 | 110,250 | 0 | 130 | 0.00 |
| exact-URL-8 | page-compared | 110,256 | 0 | 145 | 0.00 |
| exact-URL-8 | compare-lines | 110,260 | 0 | 155 | 0.00 |
| equal-none-small-exact | v47 | 5,502 | 0 | 0 | 0.00 |
| equal-none-small-exact | page-compared | 5,506 | 0 | 10 | 0.00 |
| equal-none-small-exact | compare-lines | 5,504 | 0 | 10 | 0.00 |
| equal-none-border-exact | v47 | 5,572 | 0 | 0 | 0.00 |
| equal-none-border-exact | page-compared | 5,578 | 0 | 15 | 0.00 |
| equal-none-border-exact | compare-lines | 5,581 | 0 | 5 | 0.00 |
| equal-none-medium-exact | v47 | 5,804 | 0 | 20 | 0.00 |
| equal-none-medium-exact | page-compared | 5,801 | 0 | 5 | 0.00 |
| equal-none-medium-exact | compare-lines | 5,798 | 0 | 0 | 0.00 |
| equal-none-longer-exact | v47 | 6,498 | 0 | 5 | 0.00 |
| equal-none-longer-exact | page-compared | 6,517 | 0 | 5 | 0.00 |
| equal-none-longer-exact | compare-lines | 6,505 | 0 | 15 | 0.00 |
| equal-snappy-longer-group | v47 | 6,876 | 0 | 5 | 0.00 |
| equal-snappy-longer-group | page-compared | 6,880 | 0 | 15 | 0.00 |
| equal-snappy-longer-group | compare-lines | 6,881 | 0 | 5 | 0.00 |
| equal-snappy-medium-group | v47 | 5,998 | 0 | 0 | 0.00 |
| equal-snappy-medium-group | page-compared | 5,995 | 0 | 10 | 0.00 |
| equal-snappy-medium-group | compare-lines | 5,997 | 0 | 0 | 0.00 |
| equal-snappy-border-group | v47 | 5,846 | 0 | 10 | 0.00 |
| equal-snappy-border-group | page-compared | 5,844 | 0 | 10 | 0.00 |
| equal-snappy-border-group | compare-lines | 5,838 | 0 | 20 | 0.00 |
| equal-snappy-small-group | v47 | 6,050 | 0 | 25 | 0.00 |
| equal-snappy-small-group | page-compared | 6,056 | 0 | 5 | 0.00 |
| equal-snappy-small-group | compare-lines | 6,056 | 0 | 20 | 0.00 |

4 measured runs per cell.

