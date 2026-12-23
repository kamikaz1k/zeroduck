# Worker scheduling on the last eight shards

Each direction of file order runs with each direction of query order. Both schedules use the identical installed reader, with the same eight worker limit. The default assigns files first and permits stealing remaining row groups. The other uses a shared row-group cursor. All answers are checked against DuckDB and the archived results.

The main table uses 24 timed calls per schedule per query. The timer includes startup and output. Each six-round block balances position and previous engine. Larger ratios favor row groups over files. CPU compares guest time, including other work in the guest.

| Query | Files ms | Groups ms | DuckDB ms | Files / groups | Files ascending | Files descending | CPU ratio | Wins | DuckDB / groups |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 18.79 | 20.12 | 36.04 | 0.938× | 0.900× | 0.976× | 0.929× | 4/24 | 1.791× |
| Users by agent | 18.78 | 18.90 | 34.93 | 0.944× | 0.913× | 0.995× | 0.947× | 6/24 | 1.843× |
| Users by language | 20.18 | 20.78 | 43.34 | 0.951× | 0.939× | 0.962× | 0.953× | 7/24 | 2.041× |
| Users by campaign source | 8.68 | 9.78 | 12.28 | 0.874× | 0.919× | 0.868× | 0.843× | 3/24 | 1.252× |
| Top titles by users | 125.05 | 137.64 | 259.10 | 0.936× | 0.903× | 0.958× | 0.994× | 8/24 | 1.958× |
| Country and OS | 19.94 | 19.56 | 23.66 | 0.975× | 0.909× | 1.106× | 1.020× | 11/24 | 1.231× |
| Minor version and OS | 24.99 | 22.35 | 23.37 | 1.097× | 0.757× | 1.319× | 1.153× | 15/24 | 0.995× |
| Original URL and search engine | 99.98 | 105.00 | 102.42 | 0.963× | 0.920× | 0.973× | 1.007× | 9/24 | 1.008× |
| Distinct original URLs | 73.66 | 78.27 | 95.69 | 0.947× | 0.961× | 0.916× | 0.968× | 5/24 | 1.196× |
| Distinct titles | 81.75 | 96.15 | 126.06 | 0.856× | 0.852× | 0.858× | 0.956× | 3/24 | 1.304× |
| Distinct campaigns | 1.77 | 2.46 | 5.78 | 0.739× | 0.745× | 0.701× | 0.575× | 1/24 | 2.275× |
| Distinct client addresses | 10.47 | 11.26 | 26.54 | 0.925× | 0.953× | 0.889× | 0.918× | 4/24 | 2.359× |
| Referer contains www. | 29.81 | 31.44 | 95.70 | 0.974× | 0.933× | 0.976× | 0.968× | 7/24 | 3.013× |
| Original URL starts with https:// | 5.37 | 6.96 | 26.69 | 0.817× | 0.758× | 0.845× | 0.843× | 1/24 | 3.725× |

Summing independent query medians, files took 539.22 ms, groups 580.67 ms and DuckDB 911.61 ms. This gives 1.691× for files and 1.570× for groups.

## Untimed worker diagnostics

Median of twelve separate calls for each query and schedule across both file orders and both query orders. Wait means the average gap between a producer finishing and the last producer finishing. Scan runs from launch through that last finish. The percentage is the median of the within-call ratios. It includes scheduling effects. Opens counts all workers and can include a file being reopened. Reduction, ranking, output and teardown are outside these intervals.

| Query | Files scan ms | Wait ms | Share | Opens | Groups scan ms | Wait ms | Share | Opens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 13.22 | 1.19 | 9.8% | 8 | 12.43 | 1.49 | 11.1% | 64 |
| Users by agent | 15.26 | 1.18 | 8.5% | 8 | 12.57 | 1.31 | 10.0% | 64 |
| Users by language | 14.50 | 1.06 | 8.4% | 8 | 13.38 | 1.11 | 6.7% | 64 |
| Users by campaign source | 5.55 | 0.57 | 9.9% | 8 | 6.47 | 0.68 | 10.4% | 64 |
| Top titles by users | 103.07 | 10.53 | 10.1% | 8 | 96.55 | 16.19 | 16.6% | 64 |
| Country and OS | 16.70 | 1.53 | 8.1% | 8 | 15.59 | 1.50 | 9.2% | 64 |
| Minor version and OS | 27.13 | 2.18 | 7.7% | 8 | 20.29 | 1.84 | 9.0% | 64 |
| Original URL and search engine | 75.39 | 11.59 | 15.6% | 8 | 86.71 | 19.64 | 22.5% | 64 |
| Distinct original URLs | 67.99 | 13.17 | 17.9% | 8 | 73.87 | 16.90 | 20.6% | 64 |
| Distinct titles | 76.41 | 9.15 | 11.9% | 8 | 87.77 | 15.40 | 16.8% | 64 |
| Distinct campaigns | 1.06 | 0.15 | 14.1% | 8 | 1.75 | 0.11 | 6.6% | 64 |
| Distinct client addresses | 6.19 | 0.48 | 7.4% | 8 | 6.93 | 0.67 | 8.3% | 64 |
| Referer contains www. | 29.96 | 3.83 | 12.3% | 8 | 29.42 | 3.82 | 13.0% | 64 |
| Original URL starts with https:// | 4.79 | 0.53 | 11.5% | 8 | 6.11 | 1.44 | 22.0% | 64 |

[Drivers](fieldschedule48-drivers.sha256) · [All raw data checksums](fieldschedule48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [fieldschedule48-a-load](fieldschedule48-a-load.csv) | 4 | 0 | 452 | 3 | 10,100 | 9,726 | [Before](fieldschedule48-a-load-start.txt) · [After](fieldschedule48-a-load-end.txt) |
| [fieldschedule48-b-load](fieldschedule48-b-load.csv) | 9 | 0 | 284 | 4 | 7,811 | 9,199 | [Before](fieldschedule48-b-load-start.txt) · [After](fieldschedule48-b-load-end.txt) |
| [fieldschedule48-c-load](fieldschedule48-c-load.csv) | 15 | 0 | 506 | 4 | 16,211 | 14,895 | [Before](fieldschedule48-c-load-start.txt) · [After](fieldschedule48-c-load-end.txt) |
| [fieldschedule48-d-load](fieldschedule48-d-load.csv) | 4 | 0 | 367 | 3 | 5,287 | 4,746 | [Before](fieldschedule48-d-load-start.txt) · [After](fieldschedule48-d-load-end.txt) |
