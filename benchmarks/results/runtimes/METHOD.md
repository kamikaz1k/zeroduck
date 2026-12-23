# Comparing runtimes on Apple Silicon

## Environment

One 10-core, 32 GiB Apple Silicon MacBook Pro running macOS 26.5.2.
Apple container CLI 1.0.0 used Linux 6.18.15. Docker Desktop with Engine
28.4.0 used LinuxKit 6.10.14. The existing ARM64 rust:1.90-slim-bookworm
image was exported from Docker and loaded into Apple Container. Both
programs are prebuilt. No Rust code runs in the query engine. Each guest
copied the same [packed reader](../../../engine/table.hex) and DuckDB
2.0.1 CLI into local storage before timing. The [Docker](docker-stage.log)
and [Apple](apple-stage.log) logs record versions, hashes and filesystems.

Both benchmark runners requested eight CPUs and 5 GiB with networking
disabled, no capabilities, UID 65534 and read-only host inputs. Apple
exposed nine logical CPUs. Both runners used taskset on guest CPUs 0–7
and checked nproc. This constrains the eligible guest CPU set. It does
not pin a worker to a particular Apple performance core. Docker used an
eight-CPU quota and 5 GiB cgroup limit inside its existing shared VM.
Apple used a separate 5 GiB VM, including its kernel. Docker already had
other containers running. We left them alone. This measures the local
setup including the different kernels and background activity.

## Inputs

- The [four-million-row projections](../decode/README.md) include URL
  with and without Snappy and Title with Snappy. Both engines filter
  IsRefresh equal to zero and exclude empty keys. Counts select 3,605,953
  URL rows and 2,985,160 Title rows. Top 1 groups by the string and returns
  the most frequent key and count. Parallel queries use row-group scheduling.
- The 12-file taxi projection filters PULocationID below 100 and computes
  counts, sum, extrema and the exact average fraction of cents. Of
  41,169,720 rows, 6,805,040 match. Parallel scans use file scheduling.
- Q37 and Q38 use 100 ClickBench shards, 99,997,497 rows and five filter
  columns, ranking ten URLs or titles. The original directory was 14.45 GiB
  and the Docker filesystem had around 15 GiB free. To keep free space
  available we [projected](../../runtime_data.py) the six required columns
  from every shard, re-encoding as Snappy Parquet. Every row group was
  compared to the source, retaining order and boundaries. The original
  layout was also tested on both host mounts. Output hashes had to match
  the [prior report results](../writers/reports.log). Parallel scans use
  file scheduling.

Both runtime guests mounted the same Mac directories. For local reads,
[staging](../../runtime_stage.sh) copied the same 124 files to an ext4
Docker volume or the Apple VM's ext4 root disk and verified SHA-256
digests. The [projected manifest](projected.sha256) pins all 100 report
files. The matching checksum of the other 24 digests appears in each
staging log. Staging and filesystem sync ran outside the query timer.
The initial smoke tests overlapped staging, so the copy times are
diagnostic only.

## Timing and validation

The [matrix](../../runtime_matrix.sh) ran each configuration in sequence,
then repeated in reverse configuration and case order. See the
[order log](order.log). Each case in each block used one warmup pair
and four measured pairs, alternating engine order. Both blocks ran in
the same two long-lived containers. No cache flushes were attempted.
A reference read precedes each case. The [guest harness](../../runtime_guest.sh)
measures a new ZeroLang process and a resident DuckDB CLI from query
submission through output to a guest-local file. Both include output.
Every result is byte-compared after stopping the timer. The
[report](../../runtime_report.py) checks all recorded result hashes and
sample counts, then pools eight warm observations per engine and case.
Ratios of medians and geometric means use the same cases in every
configuration. The median absolute deviation divided by the median
describes typical variation. It can miss occasional long stalls.
There are only two passes on one machine.

After the timing runs, a separate pass starts each engine from scratch
and samples Linux smaps_rollup for the parent and children with a 1 ms
sleep between sweeps. Apple’s guest omits the per-task children file,
so the [sampler](../../runtime_pss.awk) matches parent IDs in both guests.
It discards incomplete reads when a worker exits. Only the final memory
pass is reported. Earlier attempts in the order log were used to debug
process discovery and sampling races. Peak proportional set size includes resident file
pages mapped to each process, so it can differ between mount types.
Sampling can miss short peaks. These figures cannot measure total host
VM overhead. The raw files ending in -3.csv include anonymous PSS and
sample counts. Files ending in -1.csv and -2.csv include the timings in
microseconds. Round zero and smoke files are excluded.

The [one-shot comparison](../../runtime_startup.py) uses macOS monotonic
wall time around an entire fresh container invocation, including CLI
startup, execution and return. Both services are running and images cached.
Each runs the same URL count against host-mounted input and binaries,
checks 3,605,953, and exits. Report the median after one warmup and four
measured runs for each combination. This is a separate deployment test.

## Reproduce

With the existing data, PyArrow 26.0.1, ZeroLang packer and Linux ARM64
DuckDB CLI in place, start Docker Desktop and Apple's container service.
Import the same local image with `docker image save rust:1.90-slim-bookworm | container image load`
if needed. Run `bash benchmarks/runtimes.sh` at the project root.
The [driver](../../runtimes.sh) creates its own output directory, starts
two disposable guests, runs the checks and removes those guests on exit.
