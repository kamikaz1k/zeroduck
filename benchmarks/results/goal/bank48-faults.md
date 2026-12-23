## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [bank48-fault](bank48-fault.csv) · [Reader checksums](bank48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | bank-four | 24,879 | 0 | 65 | 0.00 |
| original37 | bank-peek | 24,742 | 0 | 70 | 0.00 |
| original37 | bank-fold | 24,879 | 0 | 45 | 0.00 |
| original38 | bank-four | 13,980 | 0 | 35 | 0.00 |
| original38 | bank-peek | 13,984 | 0 | 20 | 0.00 |
| original38 | bank-fold | 13,983 | 0 | 45 | 0.00 |
| phrases8 | bank-four | 29,928 | 0 | 100 | 0.00 |
| phrases8 | bank-peek | 29,918 | 0 | 65 | 0.00 |
| phrases8 | bank-fold | 29,943 | 0 | 75 | 0.00 |
| top8 | bank-four | 30,036 | 0 | 45 | 0.00 |
| top8 | bank-peek | 30,026 | 0 | 55 | 0.00 |
| top8 | bank-fold | 30,036 | 0 | 45 | 0.00 |
| phrases100 | bank-four | 193,745 | 0 | 7,110 | 0.00 |
| phrases100 | bank-peek | 193,744 | 0 | 3,310 | 0.00 |
| phrases100 | bank-fold | 193,800 | 0 | 8,075 | 0.00 |
| top100 | bank-four | 193,803 | 0 | 280 | 0.00 |
| top100 | bank-peek | 193,814 | 0 | 250 | 0.00 |
| top100 | bank-fold | 193,764 | 0 | 280 | 0.00 |
| report-Q14-100 | bank-four | 272,482 | 0 | 1,080 | 0.00 |
| report-Q14-100 | bank-peek | 272,334 | 0 | 1,560 | 0.00 |
| report-Q14-100 | bank-fold | 272,463 | 0 | 1,035 | 0.00 |
| report-Q15-100 | bank-four | 230,938 | 0 | 2,035 | 0.00 |
| report-Q15-100 | bank-peek | 230,965 | 0 | 1,280 | 0.00 |
| report-Q15-100 | bank-fold | 230,833 | 0 | 975 | 0.00 |
| self-many-group | bank-four | 20,406 | 0 | 170 | 0.00 |
| self-many-group | bank-peek | 20,408 | 0 | 50 | 0.00 |
| self-many-group | bank-fold | 20,406 | 0 | 100 | 0.00 |
| large-8-exact | bank-four | 132,316 | 0 | 585 | 0.00 |
| large-8-exact | bank-peek | 132,326 | 0 | 670 | 0.00 |
| large-8-exact | bank-fold | 132,326 | 0 | 630 | 0.00 |

4 measured runs per cell.

