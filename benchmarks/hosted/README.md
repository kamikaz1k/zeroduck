# ZeroDuck on GitHub-hosted Linux ARM64

The published [Apple Silicon experiment](../results/sql-compact/README.md)
used an eight-vCPU Linux guest with 5 GiB of RAM. This comparison uses
GitHub's standard public `ubuntu-24.04-arm` machines. [GitHub lists four
vCPUs and 16 GB of memory](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
for this label. Both engines execute natively on the same VM. Every job
starts with freshly downloaded input. Timing begins after setup and warmup.

## Runs and controls

| Run | Job | Configuration order | First query order |
|---|---|---|---|
| [Reference](https://github.com/kamikaz1k/zeroduck/actions/runs/51722237110) | Reference | Release | Forward |
| [Repeats](https://github.com/kamikaz1k/zeroduck/actions/runs/51722940107) | A | Release → four → eight | Reverse |
| [Repeats](https://github.com/kamikaz1k/zeroduck/actions/runs/51722940107) | B | Four → eight → release | Forward |
| [Repeats](https://github.com/kamikaz1k/zeroduck/actions/runs/51722940107) | C | Eight → release → four | Reverse |

- **Release** uses the [published reader](https://github.com/kamikaz1k/zeroduck/commit/5f97ac9b77f11319b39c7956045887d653d7bdbe),
  which can launch eight child workers, with DuckDB at this VM's default of four threads.
- **Four** sets both limits to four. [The test build](control.sh) changes
  just two literal worker limits, one in each scan kernel. A binary comparison
  checks every other byte. This image is only a control.
- **Eight** uses the published reader with DuckDB set to eight threads, as
  in the Apple guest. Both engines still share a four-vCPU ceiling.

We rotate the three configurations so each runs first, second and last.
Both query directions run in each setting. The [untimed process check](workers.py)
counts children for a 100-shard filter and a 100-shard join. Worker counts
and physical CPU counts are different quantities.

The [setup pilot](https://github.com/kamikaz1k/zeroduck/actions/runs/51721854229)
tested only the 14 additional statements. Its observations are excluded.
The first setup attempt stopped on missing optional cgroup telemetry before
either engine ran. The workflow now records quota files only when present.

## Timing and validation

1. [Setup](setup.sh) checksums the ZeroLang packer, builds the unmodified
   reader and monotonic clock and verifies the DuckDB 2.0.1 ARM64 CLI.
   Each binary matches the Apple guest's Linux binary byte for byte.
2. [Prepare](inputs.sh) downloads all 100 original ClickBench partitions
   and the 2024 yellow taxi source. It recreates the projections, generated
   TPC-H data and synthetic join fixtures. Python, NumPy, PyArrow and DuckDB's
   signed TPC-H extension are used for setup. We require the original
   hashes of [140 single-table inputs](../sql/check_inputs.sh) and
   [60 join fixtures](../results/sql-compact/direct/fixtures.sha256).
3. Run [18 primary queries](../results/sql/archive.tsv),
   [14 additional queries](../sql/other.tsv) and
   [18 aggregate joins](../sql/joins/cases.tsv). The join panel exercises
   nine SQL statements on different inputs. These curated workloads are
   separate from the complete ClickBench and TPC-H suites.
4. [Single-table](../sql/bench.sh) and [join](../sql/joins/guest.sh)
   drivers alternate engine order. Both engines parse, bind, plan, execute,
   and write CSV. ZeroDuck starts a process per query. DuckDB keeps a CLI
   open per direct query block or per list direction. Join views are set
   up before timing, and ZeroDuck receives their paths as arguments.
   Every result is checked against the known answer after stopping the
   monotonic clock. The first run of each block is a warmup.
5. In each direction, release timings use eight pairs per single-table
   query, 12 per join and six back-to-back passes per single-table panel.
   The two worker controls use four pairs per single-table query, six per
   join and no full lists. Linux VM counters bracket each block. These
   counters cannot measure load on the underlying physical host.

A **summed ratio** divides the sum of DuckDB's per-query median times by
the equivalent ZeroDuck sum. Long queries contribute more. The
**geometric mean** gives each query equal weight using its median paired
ratio. Counts of wins and 2× results also use the median paired ratio.
A **full-list ratio** divides the two elapsed totals for one paired
pass through a panel, then takes the median across passes. Each total
sums the timed calls only. Shell checks and timing gaps are excluded.

Compare per-VM ratios before pooling samples. The median of four
per-VM ratios gives each VM one vote. Pooling equal numbers of samples
by query matches the published Apple method. It can produce a different
number. A four-VM range describes these observations and cannot predict
the full range of future GitHub machines.

## Recheck the saved study

The [saved results](../results/hosted-arm64/README.md) retain the CSVs,
logs and Linux counters needed for an offline audit after Actions artifacts
expire. Each VM directory includes a receipt with the original archive
digest, commit, run ID and artifact ID. The files in Git omit five setup
logs and, on the repeats, the three derived JSON reports.

From the repository root, run the standard-library comparison first. The
second command also requires the DuckDB Python package. It checks the
headline numbers with an [independent SQL aggregation](totals.sql) and
verifies that changing a digest, thread count, answer or schedule breaks
the audit.

```sh
python3 -B benchmarks/hosted/campaign.py
python3 -B tests/check_hosted.py
```

To quantify repeatability, take each direct query block separately.
Find the median absolute deviation of that engine's eight primary timings
from the block median, divide by that median and take the median of those
fractions across blocks. This keeps between-VM differences and the
absolute costs of different queries out of the within-block measure.
The Apple calculation reads the same reader's original timings.

## Recheck a downloaded artifact

Use Python 3.12 or later with assertions enabled from the repository root.
The offline report uses the standard library.

```sh
gh run download 51722237110 -R kamikaz1k/zeroduck -D .build/repeats
gh run download 51722940107 -R kamikaz1k/zeroduck -D .build/repeats
python3 -B benchmarks/hosted/report.py release .build/repeats/hosted-arm64-*
python3 -B benchmarks/hosted/report.py four .build/repeats/hosted-arm64-[abc]
python3 -B benchmarks/hosted/report.py eight .build/repeats/hosted-arm64-[abc]
```

[The workflow](../../.github/workflows/hosted-arm64.yml) is restricted to
the `bench/hosted-arm64` branch, changes to its workflow or hosted scripts,
and commit subjects beginning with `Run hosted ARM64`. It has read-only
repository access. No data files or executables are included in the
uploaded timing artifacts. Rerun all jobs on the linked commit to repeat
the experiment on fresh VMs.
