# Where the join workers spend time

The current 82,576-byte reader assigns whole files to eight workers.
In the [instrumented comparison](sample/workers.csv), the median time
between the first and last worker finishing the SF10 supplier total
was 106 ms. Sharing the row groups within those files reduced it to
2.6 ms. On ClickBench the original spread was already only 6.5 ms.
There is little unused parallelism to recover on that scan.

| SQL join | Worker samples | Snappy | Dictionary IDs | Key probe | Measure update | First to last finish, files → groups |
|---|---:|---:|---:|---:|---:|---:|
| Taxi, unique keys | 1,237 | 10.1% | 29.8% | 15.5% | 41.1% | 20.0 → 0.7 ms |
| Filtered lineitem | 3,450 | 72.9% | 4.5% | 7.8% | 13.2% | 58.6 → 1.2 ms |
| Filtered lineitem by attribute | 7,079 | 49.0% | 3.4% | 25.2% | 21.2% | 94.5 → 2.4 ms |
| 100k suppliers | 5,478 | 87.5% | 0.0% | 3.0% | 8.7% | 105.6 → 2.6 ms |
| 100k suppliers by nation | 5,906 | 85.3% | 0.0% | 7.8% | 6.1% | 110.5 → 2.4 ms |
| ClickBench | 4,241 | 36.6% | 24.9% | 9.2% | 23.2% | 6.5 → 3.6 ms |

The [program counter samples](sample/pc.csv) in the table use whole-file
claims. Shares divide counts at the indicated instruction ranges by all
worker samples for the query. Remaining samples include file operations,
metadata, scheduling, other decoders and recording. Each configuration ran
16 times with a CPU timer and 16 separately with just timestamps. The
[two probes](../../sql/joins/profile/sample.hex) record the interrupted PC
or process start and finish, including process CPU time. The time between
the first and last finish measures the long tail. Other workers can
already be making progress during that time, so direct timing is needed
to measure the savings.

The Apple Linux guest has no exposed hardware performance counters.
SIGPROF requests 500 µs of CPU per tick and has much coarser effective
granularity. Samples can arrive after the costly instruction, and very
short workers can finish without a sample. Page faults, branch misses,
cache misses and individual instruction latency cannot be inferred from
these counts. See the [collection script](../../sql/joins/profile/collect.sh)
and [verified answers](sample/profile.log).

The [scheduling trial](claims/) and [decoder trial](codec/) used separate
binaries with no probes. In the first trial, sharing row groups reduced
the sum of 18 query medians from 1,157 to 961 ms. In the second, reusing
the single-table Snappy decoder with the same row-group schedule reduced
it from 933 to 721 ms. Different host conditions separate these trials.
Compare engines only within the same trial.

## Which column costs the most?

A [second probe](../../sql/joins/profile/column.hex) records the
active column in the low two bits of each aligned program counter.
Both readers in this comparison share row groups. The [records](column/columns.csv)
contain 89,197 samples across 704 checked queries. Only the Snappy
instruction ranges use the descriptor for classification.

| Scan | Snappy samples on key | On measure | Snappy share of worker samples before → after reuse |
|---|---:|---:|---:|
| Filtered lineitem | 23 | 3,016 | 73.0% → 58.7% |
| Grouped lineitem | 29 | 2,454 | 45.8% → 34.3% |
| 100k suppliers | 2,833 | 3,087 | 86.5% → 79.5% |

The two count columns use the original join decoder. On lineitem, tuning
decompression only for the key would have missed almost all of the cost.
The supplier projection benefits on both columns. A falling percentage
alone cannot establish a speedup. The [unprofiled comparison](codec/)
keeps scheduling constant and measures elapsed time.

The unique taxi lookup has a different pattern. In the original
whole-file profile, 41.1% of worker samples were in the measure pass,
29.8% in dictionary decoding and 10.1% in Snappy. Duplicate keys shift
37.3% into probing, with 36.3% in the measure pass. Reusing a decoder
can only address a small fraction of either query.

On the dense 131,072-group output, the parent frequently appeared at
the instruction following the CSV write. We observed 132 out of 361
parent samples there on the old decoder and 122 out of 339 on the new
one. This motivated the [buffering test](buffer/). These are fractions
of parent samples alone. Wall time also includes parallel worker scans.
