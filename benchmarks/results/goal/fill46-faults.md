## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [fill46-cost](fill46-cost.csv) · [Reader checksums](fill46-cost.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases8 | slot-double | 29,911 | 0 | 65 | 0.00 |
| phrases8 | double-header | 28,484 | 0 | 55 | 0.00 |
| phrases8 | fill-initial | 29,734 | 0 | 50 | 0.00 |
| phrases8 | fill-slab | 30,034 | 0 | 50 | 0.00 |
| phrases100 | slot-double | 166,522 | 0 | 300 | 0.00 |
| phrases100 | double-header | 154,730 | 0 | 315 | 0.00 |
| phrases100 | fill-initial | 166,326 | 0 | 250 | 0.00 |
| phrases100 | fill-slab | 166,682 | 0 | 200 | 0.00 |
| top100 | slot-double | 166,618 | 0 | 230 | 0.00 |
| top100 | double-header | 166,597 | 0 | 745 | 0.00 |
| top100 | fill-initial | 166,440 | 0 | 485 | 0.00 |
| top100 | fill-slab | 166,779 | 0 | 245 | 0.00 |
| original38 | slot-double | 13,995 | 0 | 40 | 0.00 |
| original38 | double-header | 13,982 | 0 | 30 | 0.00 |
| original38 | fill-initial | 13,787 | 0 | 25 | 0.00 |
| original38 | fill-slab | 14,072 | 0 | 25 | 0.00 |
| exact-Title-8 | slot-double | 90,574 | 0 | 140 | 0.00 |
| exact-Title-8 | double-header | 87,884 | 0 | 120 | 0.00 |
| exact-Title-8 | fill-initial | 89,837 | 0 | 220 | 0.00 |
| exact-Title-8 | fill-slab | 90,698 | 0 | 150 | 0.00 |
| self-many-exact | slot-double | 20,007 | 0 | 50 | 0.00 |
| self-many-exact | double-header | 20,004 | 0 | 55 | 0.00 |
| self-many-exact | fill-initial | 19,968 | 0 | 125 | 0.00 |
| self-many-exact | fill-slab | 20,102 | 0 | 85 | 0.00 |

4 measured runs per cell.

