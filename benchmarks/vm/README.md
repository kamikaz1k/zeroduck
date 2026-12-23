# Persistent Apple benchmark guest

The named Apple container `zerolang-parquet` runs Linux ARM64 with a
40 GiB ext4 volume `zerolang-parquet-data` mounted at `/store`. Its working
directory is `/store/parquet`. The [inventory](../results/vm/inventory.csv)
covers the 100 original ClickBench shards, 100 projected shards, 12 narrow
taxi shards and 48 string controls. The [restart check](../results/vm/restart.log)
verified all 260 files and both binaries, with 20 GiB available. Keep
the host directories in place for read-only mounts. The named volume
stores the local copies independently of the writable container layer.

Run these commands from the project root. The guest was left running.
After a Mac reboot start the service and the guest if stopped.

```sh
container system start
container start zerolang-parquet
```

## Direct analytical benchmark

Use the [fixed suite](../results/goal/README.md) for the 2× performance goal.
Run one command at a time from the project root. These repack and check
the live reader. They do not replace the installed guest binary. Each
command prints a fresh directory under `.build` with the report, raw CSVs,
per-call resource logs, driver checksums and an order and identity audit.
The host inputs described below and in [the storage comparison](../results/runtimes/METHOD.md)
must already be available. DuckDB in the Apple guest must match the ARM64
CLI in `.build/runtime-bin`. The [holdout staging step](holdout.sh) also
needs `.build/real/{hits_narrow,projected-snappy,sf10/balanced}`.

```sh
bash benchmarks/vm/goal.sh apple
bash benchmarks/vm/goal.sh expanded
COMPARE=1 bash benchmarks/vm/goal.sh apple
bash benchmarks/vm/goal.sh cold
bash benchmarks/vm/goal.sh apple-host
COMPARE=1 bash benchmarks/vm/goal.sh docker
```

The default is a direct comparison with the resident DuckDB CLI. Set
`COMPARE=1` to add the original v32 control. `ROUNDS` applies to each
of two query orders and must cover complete rotations of two or three
engines. Round zero is a separate warmup. `READER=v47` checks that the
archived runtime executable matches the current build. With no override
the driver copies the checked build to `.build/runtime-bin/release`.

The host writes `host-load.csv` every five seconds during each order,
including the start and exit status. The one-, five- and fifteen-minute
load averages include the VM itself. They provide context about other
activity on the Mac. No sample changes the guest timer, the selection of
rounds or the score. Compare both orders and the complete rotation
intervals in `audit.md` before drawing conclusions from a busy run.

For a staged build, the release scripts check the executable against
its archived hex, validate full groups and tie cutoffs in both schedules,
and preserve the raw CSVs, logs, driver copies and five-panel audit.
Run `benchmarks/table.sh` and stage the inputs below first. The benchmark
checks that the staged version matches the current `engine/table.hex`.
Use a fresh results directory for each release. For example, while v47
is the current build, run the following in order.

```sh
out=$(mktemp -d .build/release.XXXXXXXX)
READER=v47 bash benchmarks/vm/release_check.sh "$out"
READER=v47 bash benchmarks/vm/release_run.sh "$out"
```

Set `RESUME=1` only to recheck completed reports and run the remaining
panels after an interruption. The default refuses to replace existing
evidence. The [retrospective comparisons](../results/goal/history.md)
use separate runs and a fixed set of overlapping queries.

For a separate repeat of both warm local panels, supply a fresh tag.
The full campaign retains the cold and mounted controls. Host load
samples accompany both runs. Keep the first complete repeat even
when noise increases mid-run.

```sh
READER=v47 TAG=v47-repeat WARM_ONLY=1 bash benchmarks/vm/release_run.sh "$out"
```

The [release pool](release_pool.py) verifies the exact measurement
drivers archived for each local campaign. It checks the reader, timer,
DuckDB, outputs, order and resource counters before computing query
medians from all measured pairs together. Keep the two panel sizes
independent. The trace summaries still identify high-load runs.

```sh
READER=v47 TAG=v47-third WARM_ONLY=1 bash benchmarks/vm/release_run.sh "$out"
.venv/bin/python benchmarks/vm/release_pool.py v47 v47-repeat v47-third
.venv/bin/python benchmarks/vm/release_pool.py v47 v47-repeat v47-third --audit
```

The variation report splits complete paired trials by the two guest
I/O counters, by position and by query order. It verifies the engine
digests, order and resource records again. No trial is removed from the
published scores.

```sh
.venv/bin/python benchmarks/vm/goal_variation.py v47 \
  "$out"/v47{,-repeat}-{expanded,direct} > "$out/v47-variation.md"
```

For two readers and DuckDB, rotate each engine through all positions
and repeat with the readers swapping roles. This balances which engine
ran immediately before each timed invocation. Audit four complete files
in normal, reverse, swapped normal and swapped reverse order.

```sh
.venv/bin/python benchmarks/vm/goal_mirror.py v45 v46 \
  benchmarks/results/goal/{paired46,mirror46}-{a,b}.csv
```

Use `bash tests/trials48.sh --stage` for the fixed-run and grouped
pair experiments based on v47. The diagnostic reader writes counters
only after the worker barrier. Its first two ranges have four slots each.
The middle two 16 MiB slices in the trace form a single second range.
The final range has no fixed probe limit. Exclude masked page helpers
because they can share a producer slot. The result must agree with
DuckDB, and a grouped DISTINCT reduction must leave the counts unchanged.
Collect these diagnostics separately from latency.

```sh
g=benchmarks/vm/guests.sh
"$g" apple bash /scripts/vm/bank_counts.sh count-tags >"$out/counts.csv" 2>"$out/counts.err"
.venv/bin/python benchmarks/vm/bank_report.py "$out/counts.csv" >"$out/counts.md"
.venv/bin/python benchmarks/vm/adjacent_data.py >.build/vm-input/adjacent.sha256
"$g" apple bash /scripts/vm/adjacent_check.sh v47 pair-raw pair-span active-cache active-span
"$g" apple env FAMILY=active bash /scripts/vm/block_check.sh
```

The adjacent test checks every changed lane in four equal group
offsets and four signed measures. Each of the two schedules and serial
mode must match construction and DuckDB. A detector must fire for
repeated rows on the parallel direct path, and finish normally for
alternating keys and the serial shared set.

The [first-measure trial](../../tests/check_first_measure.py) uses a
word in each live byte record until the producer barrier. Four inputs
use 1,048,631 rows each and vary the number of distinct measures per
group from one through 4,096, with 55 extra measures for unique ranks.
Two smaller inputs include NULL-only and empty keys and signed extremes.
One reader substitutes the actual address of the length field for zero
to force the value that cannot use the temporary slot. The diagnostic
counts each path on eight primary workers and checks a second barrier
when present. Keep these counts separate from the timing binaries.

```sh
.venv/bin/python benchmarks/vm/degree_data.py >.build/vm-input/degree.sha256
"$g" apple bash /scripts/vm/degree_check.sh v47 first-measure first-check
"$g" apple bash /scripts/vm/first_counts.sh >"$out/first.csv" 2>"$out/first.err"
.venv/bin/python benchmarks/vm/first_report.py "$out/first.csv" >"$out/first.md"
```

The [carried hash](../../tests/check_carry_hash.py) uses the high half
of the relative-address word to avoid recomputing the same hash for
prefetch and reduction. Local and shared insertion still compare the
entire original pair. The following commands exercise base disagreement
and both full-partition and individual-pair replay.

```sh
"$g" apple bash /scripts/vm/log_base_check.sh carry-hash carry-reject
"$g" apple bash /scripts/vm/reduce_check.sh v47 carry-hash carry-plain carry-clash carry-small carry-spill
```

The primary Apple comparison uses the original 100 shards on guest ext4.
The cold control advises away clean guest pages for these files before
each invocation. The Mac may still cache them. Apple host and Docker
use the same original files on the read-only Mac mount. Both keep the six
smaller projection cases in guest storage. The Docker run starts an isolated
temporary guest with a temporary data volume and stops only its own container
on exit. Allow about 1.2 GiB of Docker space. The guest disk counter misses
host filesystem traffic, so compare major faults and latency as well.

The expanded run uses the same files and adds Q9, Q11, Q14 and Q15.
It always reports the 18-query score separately. For the extra grouped
controls, build the fanout inputs before the next holdout staging step.
These commands use the checked executable in the read-only binary mount.

```sh
.venv/bin/python benchmarks/pair_inputs.py
bash benchmarks/vm/holdout.sh apple .build
benchmarks/vm/guests.sh apple bash /scripts/vm/pair_check.sh v45
benchmarks/vm/guests.sh apple bash /scripts/vm/fanout_check.sh v45
```

The extra substring controls use repeated text, short strings and
multilingual labels. They mix required values and NULLs, V1 and V2
pages, dictionaries, PLAIN and Snappy. The writer reads each file back
and verifies all page checksums. Stage these independently of the
fixed panels. Restage after recreating the guest or its temporary files.

```sh
.venv/bin/python benchmarks/contains_inputs.py >.build/vm-input/substrings.sha256
benchmarks/vm/guests.sh apple bash -ec '
  mkdir -p /tmp/holdout
  cp -R /inputs/substrings /tmp/holdout/
  cd /tmp/holdout/substrings
  sha256sum -c /inputs/substrings.sha256'
benchmarks/vm/guests.sh apple env BASELINE=v45 ROUNDS=6 \
  CASES='search-alternating-abac search-alternating-abaaab search-short-cba search-labels-あい' \
  bash /scripts/vm/scan_trials.sh apple find-adapt
```

The independent key controls cover high fanout, 100,003 seven-byte keys,
both byte orders at widths 2–16, UTF-8 text, single bytes and deliberate
collisions. The short-key oracle checks the full group multiset and
distinct count in file and row-group order. The timing driver alternates
exact counts and a single unambiguous winner. Run one timing at a time.

```sh
.venv/bin/python benchmarks/pair_mix_inputs.py >.build/vm-input/mix-holdout.sha256
.venv/bin/python benchmarks/short_inputs.py >.build/vm-input/short.sha256
benchmarks/vm/guests.sh apple bash -ec '
  for set in mix-holdout short; do
    mkdir -p "/tmp/holdout/$set"
    cd "/tmp/holdout/$set"
    cp /inputs/"$set"/*.parquet .
    sha256sum -c "/inputs/$set.sha256"
  done'
.venv/bin/python benchmarks/vm/hash_widths.py
benchmarks/vm/guests.sh apple bash /scripts/vm/short_check.sh tail-mul tail-pack
benchmarks/vm/guests.sh apple env BASELINE=v45 ROUNDS=8 \
  CASES='mix-many mix-dense mix-low mix-high mix-both mix-long short-be7-exact short-le3-group' \
  bash /scripts/vm/scan_trials.sh apple tail-mul tail-pack
```

For the [untimed probe study](../results/goal/mix-probes.md), pack the
four `experiments/count-*.hex` variants into `.build/runtime-bin` and
run `bash /scripts/vm/probe_counts.sh count-base count-small count-mixed count-both`
in the guest. Save stdout as `mix-counts.csv` and stderr as `mix-counts.err`
in the results directory. Repeat with
`CASES='mix-dense mix-low mix-high mix-both mix-many mix-long' REPEATS=3`
and filenames `mix-holdout.csv` and `mix-holdout.err`. The
[report](probe_report.py) validates each executable digest separately.
Counter instrumentation stays out of the timing comparisons.

The [frequency cache study](../results/goal/slot46.md) measures the
same counter in the 64-byte layout and two 32-byte layouts. The latter
reserve 64 and 96 KiB beyond the first record. The optional timestamps
match each event total to its own instrumented query. Run the tests in
the Apple guest after packing the three diagnostic readers.

```sh
for bin in slot-count-wide slot-count64 slot-count96; do
  .tools/zero pack --file "experiments/$bin.hex" --out ".build/runtime-bin/$bin" --executable
done
benchmarks/vm/guests.sh apple env COUNTERS=page REPEATS=5 \
  bash /scripts/vm/probe_counts.sh slot-count-wide slot-count64 slot-count96
benchmarks/vm/guests.sh apple env COUNTERS=page REPEATS=40 TRACE_TIME=1 \
  CASES='self-spread-group self-hot-group' \
  bash /scripts/vm/probe_counts.sh slot-count-wide slot-count64 slot-count96
.venv/bin/python benchmarks/vm/page_counters.py
```

The report uses the recorded stdout and stderr in `slot46-count.csv`,
`slot46-count.err`, `slot46-same.csv` and `slot46-same.err` under
`benchmarks/results/goal`. Keep repeats in separate files.

The [full history](../results/goal/history.md) uses the archived hex
readers on one common input per curve. The history page includes
reproduction and checksum audit commands. `tests/check_progress.py`
verifies the dashboard against the underlying results.

For a staged release, `bash benchmarks/table.sh` checks the packed
memory layout, generated queries, corrupt files and cutoff ties. Run
`READER=v46 bash benchmarks/vm/release_check.sh .build/check-v46`
from the project root for a complete pass on the staged Apple inputs.
Choose a fresh output folder. Every log must identify both the exact
reader packed from the archive and the pinned DuckDB CLI. The checks
require the auxiliary datasets and control binaries described here.
No latency results come from this pass.

From v47 onward the guest checks also use the mixed dictionary and
PLAIN fixtures and the byte mutation oracle. Build the extra controls
from the project root before the first run. Staging compares an existing
trial with its packed bytes and stops if they differ.

```sh
bash tests/trials47.sh --stage
.venv/bin/python tests/page_order_cases.py .build/vm-input/page-order
.venv/bin/python tests/cover_keys.py .build/vm-input/cover
.venv/bin/python benchmarks/vm/reservation_data.py >.build/vm-input/reservations.sha256
.venv/bin/python tests/snappy_overlap_cases.py .build/snappy-overlaps
benchmarks/vm/guests.sh apple bash /scripts/vm/page_order_check.sh page-order
benchmarks/vm/guests.sh apple bash /scripts/vm/cover_check.sh cover-copy cover-match cover-both cover-clash
benchmarks/vm/guests.sh apple bash /scripts/vm/reservation_check.sh gap-index gap-fast gap-flush gap-must gap-clone gap-partial gap-status
benchmarks/vm/guests.sh apple bash /scripts/vm/log_base_check.sh
```

The [page probes](page_order_check.sh) trip only when a page actually
uses the metadata shortcut. The two detector images compare archived
v46 to the corrected register assignment. The [mutation oracle](cover_check.sh)
checks the complete byte strings and counts, including lengths that
straddle two vector loads. The [Snappy overlap check](overlap_check.sh)
runs in the fixture container with `.build` mounted read-only at
`/bench`. It compares bytes against both construction and DuckDB.
These probes and all injected failures are excluded from latency runs.

For the grouped distinct trials use [integer checks](int_check.sh),
[fanout](fanout_check.sh), [rank cutoffs](rank_real.sh) and
[complete pairs](pair_check.sh). The three `marker-` controls limit the
partition size, force a shared replay or fail the optional mapping.
The [log hint test](log_hint_check.sh) confirms whether the guest accepted
the hint and checks an injected error against ordinary results.
[Growth checks](growth_check.sh) reuse the inputs from `large_check.sh`
and revisit every key from the first three files in reverse file order.
They compare every output group and detect whether the new path ran.
The [reservation walk](reservation_check.sh) includes a real empty byte
key with inline integer zero, lost insertions, a 1 MiB key and mixed
data page versions. It checks the exact key set and all frequencies
against two independent answers. The [compact log](log_base_check.sh)
test forces disagreement over the shared base. It requires a clean
rejection before any result bytes are emitted. The [packed log checks](../../tests/check_compact_log.py)
verify both 3 KiB and 12 KiB claims and the two replay paths.

### Balanced comparison order

In supplemental runs with a control, DuckDB and one to three candidates,
set `CROSSOVER=1` and `ROUNDS=6`, `12` or `20` respectively, or a multiple
of the corresponding block size. The code in [scan_trials.sh](scan_trials.sh)
records the sequence in the log. Each engine appears once at each position
in every square of three, four or five rounds. Across the complete block,
every engine follows each other engine equally often, including at the
warmup boundary and between rounds. This balances which program runs
immediately before an engine. It cannot remove host or VM variability.
The [reader](goal_report.py) verifies both properties and compares the
order against the raw CSV. [Tests](../../tests/check_rotation.py) include
incomplete blocks, repeated rows and out-of-order samples. Retain the
usual rotations for the original release panels.

After validation, run the release campaign with a fresh output path.
The Apple guest must still have the full table and the additional
inputs. Docker needs the host files for the second runtime.

```sh
READER=v46 bash benchmarks/vm/release_run.sh .build/measure-v46
```

The [driver](release_run.sh) runs both query orders and records the
timing scripts, resource counters, load samples and environment for
each panel. It checks the checksums again after copying them. The
expanded panel gets eight rounds per order, the core ten, Docker with
the v32 control six, the Apple host mount four and the cold guest
four. Each starts with a separate warmup. One audit verifies identical
answers, ordered rotations and binary digests across all five panels.
Set `RESUME=1` to reuse completed panels from an interrupted run in the
same folder. Choose a new tag such as `TAG=v46-repeat` for a new run.
Keep the two storage placements and both runtimes separate.

To resample the retained reader, build `benchmarks/sampler-v46.hex`
as `.build/runtime-bin/profile46` and verify it with
`tests/check_rank_sampler.py`. The instrumented reader runs separately
from the timing panel. Every sampled result is compared to the checked
release and DuckDB.

```sh
.tools/zero pack --file benchmarks/sampler-v46.hex --out .build/runtime-bin/profile46 --executable
.venv/bin/python tests/check_rank_sampler.py .build/runtime-bin/v46 .build/profile45 .build/runtime-bin/profile46
benchmarks/vm/guests.sh apple env REPS=4 BASELINE=v46 PROFILE=profile46 \
  CASES='phrases100 top100 report-Q9-100 report-Q11-100 report-Q14-100 report-Q15-100 google100' \
  bash /scripts/vm/scan_profile.sh >.build/v46-profile.csv 2>.build/v46-profile.log
.venv/bin/python benchmarks/vm/goal_profile.py v46 .build/v46-profile.csv
```

`rank_real.sh` checks the 100-shard ranked reports at K of 1, 10,
63, 64 and, when supported, 65 under both schedules. The DuckDB
reference retains up to 4,096 rows. The comparison fails if the last
row could still be tied at K with additional rows. Each returned row
must be unique, present in the reference and carry the count belonging to
its rank. The timed queries retain their stricter canonical comparisons.

The large-key holdout grows by exactly 1,048,576 new four-byte keys
per file. Each file has the same ten six-byte ranking leaders, plus
an empty key and a NULL. Each run first checks DuckDB against those
known answers. It checks the complete count and ten leaders separately,
then tests failure without partial output at the actual sort and record
limits. Generate the files on the host once. The guest script verifies
their checksums on the local copy before any queries. The files take
about 224 MiB in each location. Build the probe experiments first.

```sh
.venv/bin/python benchmarks/vm/large_keys.py > .build/vm-input/large-keys.sha256
for trial in tier-4 tier-16 tier-32 tier-trap; do
  .tools/zero pack --file "experiments/$trial.hex" --out ".build/runtime-bin/$trial" --executable
done
benchmarks/vm/guests.sh apple env DETECT=tier-trap bash /scripts/vm/short_check.sh tier-4 tier-16 tier-32
benchmarks/vm/guests.sh apple bash /scripts/vm/large_check.sh tier-4 tier-16 tier-32
```

For timed comparisons use cases such as `large-12-exact` and
`large-17-group` after staging. Keep the 28-file rejection test
outside the timing suites. The older, two-range `slot-double` reader
can spend excessive time probing a dense suffix at large scales.

The integer ID test includes an unused entry and corrupt final IDs. The
masked measure test corrupts each lane in turn, keeping the corresponding
group reference zero. The ranking cases cross 64 KiB boundaries, include
1 MiB keys and cover the change from small top K to full sorting at 65.
Each writer prints a checksum list. Pack the named trials in
`.build/runtime-bin` before running the checks. Call the same scripts
with a released reader to recheck it. Omit DETECT for ordinary comparisons.

```sh
.venv/bin/python tests/dictionary_groups.py >.build/vm-input/int-refs.sha256
.venv/bin/python tests/masked_ids.py >.build/vm-input/masked-ids.sha256
.venv/bin/python benchmarks/rank_span_inputs.py >.build/vm-input/rank-spans.sha256
benchmarks/vm/guests.sh apple bash -ec '
  for set in int-refs masked-ids rank-spans; do
    mkdir -p "/tmp/holdout/$set"
    cd "/tmp/holdout/$set"
    cp /inputs/"$set"/*.parquet .
    sha256sum -c "/inputs/$set.sha256"
  done'
benchmarks/vm/guests.sh apple env DETECT=group-detect bash /scripts/vm/int_check.sh v45 group-idmap group-mark
benchmarks/vm/guests.sh apple env DETECT=gather-detect bash /scripts/vm/masked_check.sh v45 gate-wide gate-gather
benchmarks/vm/guests.sh apple bash /scripts/vm/span_check.sh v45 gate-keys rank-noc rank-some rank-fault
benchmarks/vm/guests.sh apple env LIMITS='10 64' bash /scripts/vm/span_check.sh gate-rank-must
benchmarks/vm/guests.sh apple env REPEATS=1 \
  CASES='pairs-runs pairs-shuffled pairs-taxi pairs-quantity pairs-regions pairs-engine pairs-counter pairs-refresh report-Q9-8' \
  bash /scripts/vm/arena_check.sh v45 group-idmap group-mark
```

The all-group holdouts require nonempty output, check count order
independently and compare the full sorted rows. No cutoff tie can hide
a missing group in these cases.

The [tied ranking tests](tie_check.sh) run in `bash benchmarks/table.sh`.
They compare each returned row against the complete group set and the
count at its rank, including ties at the cutoff. Each group can appear
only once. The timed ClickBench comparisons separately require the same
set of ten winners as DuckDB.

The [progress dashboard](../../PROGRESS.html) runs offline. Rebuild it
from the archived timing files and research log with
`.venv/bin/python benchmarks/progress.py`. Its source lists the eligible
complete runs. An incomplete rotation or mismatched output digest stops
the rebuild before replacing the last snapshot.

For normal use, run one benchmark at a time. The drivers share temporary
guest output files. The default command benchmarks both original queries
against the staged binaries and saves a new result directory under .build.

```sh
bash benchmarks/vm/apple.sh
CASES='url:1 url:8 title:8 taxi:8 Q37:8 Q38:8' ROUNDS=5 bash benchmarks/vm/apple.sh
benchmarks/vm/guests.sh apple ./duckdb -c "SELECT count(*) FROM read_parquet('hits/*.parquet')"
```

To test a newer reader, run the layout checks before updating the staged
copy. This is explicit so research runs stay on the selected build.

```sh
bash tests/layout.sh
cp .build/table .build/runtime-bin/table
benchmarks/vm/guests.sh apple cp /binset/table ./table
bash benchmarks/vm/apple.sh
```

Stop the guest when idle with `container stop zerolang-parquet`. The data
survives stop/start. No Mac login task or automatic restart was installed.

## Fresh setup and comparative tests

Requires the [existing benchmark inputs](../results/runtimes/METHOD.md),
the same ARM64 rust:1.90-slim-bookworm image in both stores and PyArrow
in .venv. Only use the following provisioning commands for a new volume
and guest. If the named volume exists with valid files, reuse it.

```sh
mkdir -p .build/vm-input
cp benchmarks/results/vm/files.sha256 .build/vm-input/
container volume create -s 40G zerolang-parquet-data
container run --rm --network none --cap-drop ALL --cap-add CHOWN \
  -v zerolang-parquet-data:/store rust:1.90-slim-bookworm \
  bash -ec 'mkdir /store/parquet && chown 65534:65534 /store/parquet'
benchmarks/vm/guests.sh create
benchmarks/vm/guests.sh apple bash /scripts/vm/stage.sh apple
```

The full study uses a disposable Docker control. Run the first two
commands once to cache only the external diagnostic sources and Debian
compiler packages. Both benchmark guests stay offline. The comparison
verifies binaries and data, then runs the individual drivers and writes
a fresh report. The compiler and assembly changes are confined to the
standalone Snappy replay. The query path uses the unchanged binaries.

```sh
bash benchmarks/vm/snappy_sources.sh
bash benchmarks/vm/compiler.sh
bash benchmarks/vm/compare.sh
```

To validate and regenerate the published tables from recorded samples,
run `.venv/bin/python benchmarks/vm/report.py`. The [study](../results/vm/README.md)
explains the controls, what each timer includes and the limitations.

## Two-order experiments

[trials48.tsv](trials48.tsv) lists the reader, control, inputs and
round count for each comparison. The [runner](trial_orders.py) expects
the verified binaries in `.build/runtime-bin` and a running Apple guest
with the files and fixtures already staged. Run `bash tests/trials48.sh
--stage` to check the v47-based candidates and stage any missing copies.
The earlier v46 experiments have their own checks. From the project root,
use a new results directory for each independent repeat.

```sh
dir=$(mktemp -d .build/string-orders.XXXXXX)
.venv/bin/python benchmarks/vm/trial_orders.py strings47 "$dir"
.venv/bin/python benchmarks/vm/trial_orders.py strings47 "$dir" --audit
```

Every timed result is compared to DuckDB. Both passes run the same
cases with opposite query and candidate order. On local files, the
schedule balances engine positions and the preceding engine across
round boundaries. The shorter host-mounted and cold controls rotate
positions only. No runs with reads or host paging are excluded.

The runner records the selected row, hashes of the drivers and binaries,
raw timings, guest resource counters, host load, and system-wide paging
before and after each pass. `--audit` checks the evidence against those
hashes and rebuilds all the reports in memory for an exact comparison.
It requires the same drivers and staged binaries and runs no queries.
The summary separates the selected suite queries from independent
controls. The range from dropping one rotation at a time measures
sensitivity to a single block. It is not a confidence interval.
Use the complete release panels to judge the 2× goal.

### Group and dictionary checks before timing

Use the [small and large group sets](degree_data.py) and the existing
staged Parquet inputs above. The test below prepares two additional
families of inputs. The VM reads the host checksums and inputs via
the read-only mount, copies them to temporary guest storage and verifies
the copies. Run these separately from any timing campaign.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/slot_data.py >.build/vm-input/slot-pairs.sha256
.venv/bin/python tests/byte_id_refs.py >.build/vm-input/byte-refs.sha256
"$g" apple bash /scripts/vm/degree_check.sh v47 first-late first-guide first-short
"$g" apple bash /scripts/vm/late_check.sh
"$g" apple bash /scripts/vm/slot_check.sh
"$g" apple bash /scripts/vm/direct_check.sh v47 offset-four offset-eight
"$g" apple bash /scripts/vm/byte_refs_check.sh
```

* [Admission at 1 MiB](late_check.sh) uses two detecting readers. The
  large inputs must visit both routes. A 256-key control must stay on
  the original route. The serial execution checks the exact winners.
* [Four-byte pair slots](slot_check.sh) encounter both uniform and varied
  low bits, integer NULLs and signed extrema, and different byte keys
  sharing one probe location. The reduced-capacity build must terminate
  before emitting any output when the shared set fills.
* [Byte dictionaries](byte_refs_check.sh) include required and optional
  pages, mixed run types, all 24 widths, a sparse dictionary and the
  largest admitted dictionary. Detectors cover admission, RLE, groups
  of eight and scalar tails. The first 16 widths exercise the new
  decoder. Wider IDs retain the existing decoder. Construction,
  PyArrow and DuckDB check the valid input independently. Corrupt
  files follow a valid shard to catch early output on late failure.

For the composite counter and compact scalar experiments, stage the
same byte dictionaries and the equality, short-key and reservation
inputs. The [composite oracle](claim_check.sh) checks the full set of
groups, then each allowed winner at a cutoff tie. The [scalar checks](exact_marker_check.sh)
repeat the same dictionary across eight shards. Up to 65,536 entries can
be present with only four keys used. The two detectors distinguish a
physical reference from insertion during the dictionary scan.

```sh
.venv/bin/python benchmarks/vm/claim_data.py >.build/vm-input/claim.sha256
"$g" apple bash /scripts/vm/claim_check.sh
"$g" apple bash /scripts/vm/exact_marker_check.sh
"$g" apple bash /scripts/vm/reservation_check.sh exact-slim exact-sign exact-dense
"$g" apple env SCALES='17 27 28' bash /scripts/vm/large_check.sh exact-slim exact-sign exact-dense
```

The private-pair experiment reuses the v47 launch decision. It can
reserve an additional 1,544 MiB of virtual space for a 1 GiB pair
table and its optional 520 MiB log. The log is included only if the
original reservation succeeded. On byte groups this follows the
existing 1,284 MiB mapping within a single request. The old mappings
stay available if the decision is cancelled. Separate controls require
publication, launch a mix of processes, run out of patience immediately,
fail each mapping, force log replay, stop launching reducers early or
reduce in the parent. The [packed test](../../tests/check_vm_pairs.py)
checks their exact differences.

```sh
"$g" apple env CASES='report-Q9-8 report-Q11-8 report-Q14-8 report-Q15-8' \
  bash /scripts/vm/arena_check.sh vm-{pair,require,mixed,timeout,noalloc,nolog,small,part,parent}
"$g" apple env SCALES=8 bash /scripts/vm/pair_check.sh vm-{pair,mixed,nolog,small,require,part,parent}
"$g" apple env SCALES=100 bash /scripts/vm/pair_check.sh vm-pair
```

### Worker lifetimes and page helpers

Use a fresh directory `$out` with the staged readers above. The
[worker trace](worker_phases.sh) takes counter readings at worker
launch, last file open, completion and reduction. The parent emits a
fixed-length record per producer to standard error after waiting. A
producer that has finished can lend a slot to another producer. The
extended trace also counts the row groups claimed and retained,
primary page entries and helper launches. It measures the elapsed
lifetimes of helpers and time owners spend reaping them. Reported
worker durations overlap. Only uninstrumented readers go into the
elapsed-time comparisons.

```sh
"$g" apple env ROUNDS=8 bash /scripts/vm/worker_phases.sh >"$out/worker.csv" 2>"$out/worker.err"
.venv/bin/python benchmarks/vm/worker_phases.py "$out/worker.csv" >"$out/worker.md"
"$g" apple env TRACE_READER=helper-phases CASES='original37 original38 Q37 Q38' \
  bash /scripts/vm/worker_phases.sh >"$out/help-a.csv" 2>"$out/help-a.err"
"$g" apple env TRACE_READER=helper-phases REVERSE=1 CASES='Q38 Q37 original38 original37' \
  bash /scripts/vm/worker_phases.sh >"$out/help-b.csv" 2>"$out/help-b.err"
.venv/bin/python benchmarks/vm/helper_report.py "$out"/help-{a,b}.csv >"$out/help.md"
```

For the three timing policies in `helpers48`, repeat the second trace
with `TRACE_READER=helpers-trace-off`, `helpers-trace-soon` or
`helpers-trace-burst` in both orders. The [hook checks](../../tests/check_helper_launch.py)
compare those edits directly with the uninstrumented versions.
The probe counter uses a separate copy of each four-byte slot layout.
Only single-predicate composite cases qualify. A distant start is a
transition to the final, widely spaced range.

```sh
"$g" apple env REPEATS=5 COUNTERS=pair bash /scripts/vm/probe_counts.sh \
  tally-{four,two,room,near,middle} >"$out/slots.csv" 2>"$out/slots.err"
.venv/bin/python benchmarks/vm/slot_report.py "$out/slots.csv" >"$out/slots.md"
```

### Cache recovery and full pair partitions

The first [window trial](../results/goal/window48-withdrawn.md) was
withdrawn. Its two page-entry variants read the cache balance one
byte too early. They are absent from the timing manifest and staging
script. Only guarded copies exercise the old behavior. Use the
[alignment check](cycle_check.sh), the independent state detectors
and both exact output modes before timing `cycle48`. The corrected
reader still uses an aligned base when a page begins with the filter
asleep. These checks use the local guest inputs from the two-order
experiments above.

```sh
bash tests/trials48.sh --stage
"$g" apple bash /scripts/vm/cycle_check.sh
"$g" apple env FAMILY=probe bash /scripts/vm/block_check.sh
"$g" apple bash /scripts/vm/full_cursor_check.sh
"$g" apple env REPEATS=3 bash /scripts/vm/observed_pairs.sh observe-{cache,page,probe} \
  >"$out/observed.csv" 2>"$out/observed.err"
.venv/bin/python benchmarks/vm/observed_pairs.py "$out/observed.csv" >"$out/observed.md"
```

Each diagnostic writes the eight producers' individual counts, then
the 64 reserved log lengths. The latter belong to the entire query
and appear on worker zero's CSV row. If the second barrier writes the
same information, the script checks all 1,024 bytes before discarding
the duplicate. The report verifies both paths through the counter
totals and the accumulated partition lengths. In `full48` a worker
can mark a cursor only after an attempted reservation fails at capacity.
The [packed checks](../../tests/check_full_cursor.py) verify that this
marker always sends the pair to the exact shared set.

### Group references from dictionary IDs

The integer cases extend the same handcrafted streams as the byte
tests. They include invalid IDs in the first and second halves of an
eight-value run, tiny tails and unused entries. `plane48` uses space
already reserved for final group references. Its two-byte variant
writes IDs to the upper half, leaving room to expand each entry
after reading it. The [in-place checks](../../tests/check_integer_plane.py)
verify both offsets with the maximum supported row count.

The byte case generator verifies the written files with PyArrow and
also computes the expected result from the original values. It
changes dictionary order at every row group. The first three sets
have the same logical rows, stored in one page per chunk, many pages
or many sorted runs. Changing the page limits also changes the measure
pages. Compare readers within a layout before comparing across layouts.
The detectors in [dictionary_check.sh](dictionary_check.sh) distinguish
the first conversion, reuse in a chunk and the fallback for another
worker's dictionary. `once48` times the real reports and earlier holdouts.
The independent [dictionary matrix](dictionary_trials.tsv) uses the
same timer and engine rotations, with only the case setup changed.

```sh
.venv/bin/python tests/integer_ids.py
.venv/bin/python benchmarks/vm/dictionary_data.py
"$g" apple bash /scripts/vm/integer_ids_check.sh
"$g" apple env DETECT=integer-enter bash /scripts/vm/int_check.sh integer-{plane,batch,half}
"$g" apple bash /scripts/vm/dictionary_check.sh
.venv/bin/python benchmarks/vm/dictionary_orders.py dictionary48 "$out"
.venv/bin/python benchmarks/vm/dictionary_orders.py dictionary48 "$out" --audit
```

### Byte lookup and composite counts

`admit48` keeps the first two or four distinct positions per 16 hash
positions on the original route. Later positions start in the second
bank. Every routing bit is immutable once set. The
[packed checks](../../tests/check_admit.py) enumerate reachable bit
masks and cover odd direct arrivals at the second bank's last slot.
The runtime oracle forces both routes to collide and repeats all keys
in reverse file order. `joint48` combines the narrower pair slots with
first-count initialization and optional private mappings. Its control
is `slots-four`, a separate trial against v47. See the
[instruction-by-instruction comparison](../../tests/check_joint.py).

```sh
"$g" apple bash /scripts/vm/admit_check.sh
"$g" apple bash /scripts/vm/growth_check.sh admit-{two,four,hint}
"$g" apple env SCALES='8 17 27 28' SCHEDULES=+ bash /scripts/vm/large_check.sh admit-{two,four,hint}
"$g" apple bash /scripts/vm/claim_check.sh joint-{four,alloc,both,mixed,replay,part}
"$g" apple bash /scripts/vm/slot_check.sh joint-{four,alloc,both,mixed,replay,part}
```

### Reading consecutive Snappy commands

The first command determines the start of the second. One experiment
loads the next tag at that index before advancing the input cursor.
Another loads a word there and extracts the low tag and the next two
bytes as a possible copy distance. Both keep the original guards of
129 input and 128 output bytes. A copy still needs a validated distance
and a source covering the full logical length. The [packed check](../../tests/check_follow_tags.py)
compares all transfers with the previous loop. The [fixture writer](../../tests/follow_tags.py)
builds all 65,536 ordered pairs, including extended literal and four-byte
copy fallbacks. The [runtime check](follow_check.sh) compares every byte
and requires clean failure on each invalid second copy.

```sh
bash tests/trials48.sh --stage
.venv/bin/python tests/follow_tags.py .build/follow-tags
docker run --rm --platform linux/arm64 --network none --read-only \
  --cap-drop=ALL --security-opt=no-new-privileges --user 65534:65534 \
  -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
  --mount type=volume,destination=/tmp rust:1.90-slim-bookworm \
  bash /scripts/vm/follow_check.sh v47 follow-index follow-word
```

### Selective measure lookups

[Measure rows](measure_rows.py) counts the original physical widths,
repeated runs, packed rows and surviving rows from the four filters.
Width zero marks PLAIN pages. This is a diagnostic. The reader uses
only its own validated headers and values. Eligible pages contain
INT32 or INT64 measures and no absent rows. The narrow experiment reads
up to 16-bit IDs. The wide one handles up to 24 bits. Both validate
every logical ID into four-byte scratch and delay dictionary lookups
until a group offset survives. The third tests consecutive IDs within
one page in grouped DISTINCT only. The write position, origin of each
group offset, dictionary pointer and physical type have their own
runtime checks in measure-guard.

```sh
.venv/bin/python benchmarks/vm/measure_rows.py
.venv/bin/python tests/measure_ids.py
bash tests/trials48.sh --stage
"$g" apple bash /scripts/vm/measure_ids_check.sh
```

### Identical reader control

The noise48 trial runs two copies of v47 under distinct executable names
with direct offsets and DuckDB. The audit checks the workload, order,
timers, answers and binary identities before measuring how far the two
v47 times moved apart. Use a new output directory for a fresh run.

```sh
dest=$(mktemp -d)
.venv/bin/python benchmarks/vm/trial_orders.py noise48 "$dest"
.venv/bin/python benchmarks/vm/trial_orders.py noise48 "$dest" --audit
.venv/bin/python benchmarks/vm/noise_report.py "$dest"
```

### Complete workloads

[workload_sweep.py](workload_sweep.py) runs each query exactly once
before moving on to the other engine. Each direction starts one DuckDB
process and repeats the complete workload with that connection. It
reverses both query order across campaigns and the starting engine
between rounds. All measured data stays in the report, including guest
reads. A pass speedup uses the actual two totals for that round.
The existing release panels repeat each query back to back.

```sh
.venv/bin/python benchmarks/vm/workload_sweep.py sweep47 v47 --rounds 6 --audit
.venv/bin/python benchmarks/vm/workload_sweep.py repeat-sweep v47 --rounds 6
.venv/bin/python benchmarks/vm/workload_sweep.py repeat-sweep v47 --rounds 6 --audit
```

Use a fresh tag to run either driver again. The tag names the new
outputs in `benchmarks/results/goal`. [pressure_profile.py](pressure_profile.py)
adds a separate snapshot before and after each call. Its audit checks
that removing the extra observations restores the original shell
driver byte for byte. Both drivers accept `--pilot --rounds 2` for a
shorter four-query validation.

### Two experiments with queued byte keys

[Rank records](../../tests/check_rank_head.py) remove the pointer
field for simple byte COUNT(*) with a positive limit through 64.
Partitioned children and their final merger keep the previous layout.
Every unused tail keeps at least 64 bytes. The ranker restores pointers
for at most 64 winners before printing. [Mode witnesses](head_check.sh)
exercise ordinary, partitioned, adaptive and named-measure output.

[Early slot reads](../../tests/check_early_slot.py) keep the first
slot in an unused half of each queued hash. An occupied slot stays
immutable until the query finishes. An empty slot requires a fresh
lookup during insertion. One variant uses acquire on the early
observation. The other uses an ordinary aligned load to reject a
different tag and acquires again before a possible match. Both retain
the complete length and byte comparison. The [queue witnesses](early_check.sh)
exercise consecutive duplicates, wrong snapshots and forced collisions.

```sh
bash tests/trials48.sh --stage
g=benchmarks/vm/guests.sh
"$g" apple bash /scripts/vm/reservation_check.sh rank-head head-{rank,must,partial,failed}
"$g" apple bash /scripts/vm/early_check.sh
"$g" apple bash /scripts/vm/growth_check.sh early-{slot,relax,verify}
```

### Branch and scratch witnesses

The new range hint in `read-next` applies to a file whose device
major is zero. [read_route.sh](read_route.sh) uses a copy that exits
with status 2 on either changed branch. It runs Q6 through both paths
to all 100 originals and compares the unmodified v47 result with
DuckDB. A timing change on the ordinary local route would not establish
that the new hint helped.

[stamp_check.sh](stamp_check.sh) places all 64 partitions on one reducer
and varies their sizes. Each 32-bit slot identifies an immutable 16-byte
record with a 19-bit distance from the end, a seven-bit ordinal and six
hash bits. The ordinal is nonzero, unique for the reducer and limited
to 64. The first use of each new suffix clears that range. A stale slot
counts as empty. The separate full-clear control keeps the same slot
layout. The fixture covers signed limits, NULL-only groups, mixed
dictionaries and both page versions. Error witnesses check a stale or
out-of-range slot before loading its target.

```sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/stamp_data.py >.build/vm-input/stamps.sha256
benchmarks/vm/guests.sh apple bash /scripts/vm/read_route.sh
benchmarks/vm/guests.sh apple bash /scripts/vm/stamp_check.sh
```

### CPU cost of a fixed loop

[work_diagnostic.py](work_diagnostic.py) launches eight copies of a
[handwritten loop](../fixed_work.hex) on both sides of each query.
Wall and thread clocks bracket 4,194,304 dependent additions per copy.
The diagnostic verifies the sum, both clocks and the position of every
wave. The engine timer and guest snapshots exclude the probes. The
experiment changes pacing, so keep it separate. The probes have no role
in adjusting the scores or selecting which samples to keep.

```sh
.tools/zero pack --file benchmarks/fixed_work.hex --out .build/runtime-bin/fixed-work --executable
.venv/bin/python tests/check_fixed_work.py .build/runtime-bin/fixed-work
.venv/bin/python benchmarks/vm/work_diagnostic.py new-work v47 --rounds 8
.venv/bin/python benchmarks/vm/work_diagnostic.py new-work v47 --rounds 8 --audit
```

### Reusing anonymous key storage

This is a fixed-argument experiment. It reserves a query workspace in
ZeroLang and retains no live result. Open file descriptors, mappings
and decoded records belong to one call. An idle process may still hold
pages with the previous bytes. Use the same isolated, trusted-data test
environment as for the table reader. The ordinary installed reader
keeps its one-process-per-query interface.

[session_trials.sh](session_trials.sh) rotates five engines. A block
begins with a new ZeroLang process, measures three calls, then shuts
it down before starting the next engine. The resident DuckDB CLI
stays open for the full direction. The session time includes sending
the request and collecting its output through a pipe. The fresh v47
reader writes to a file as in the release harness. Compare the retained
layouts with the session control to isolate that interface cost.
The separate three-call metric includes the first call and shutdown.
The two directions reverse query and position order. All 21 inputs
and answer digests come from the first order of the initial probe
experiment (`starts48-a`).

```sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/session_data.py >.build/vm-input/session-data.sha256
benchmarks/vm/guests.sh apple bash /scripts/vm/session_change.sh
.venv/bin/python benchmarks/vm/session_trials.py new-session --pilot
.venv/bin/python benchmarks/vm/session_trials.py new-session --pilot --audit
.venv/bin/python benchmarks/vm/session_trials.py new-session-full
.venv/bin/python benchmarks/vm/session_trials.py new-session-full --audit
```

Use fresh tags for new measurements. [Static checks](../../tests/check_session.py)
cover each mapping site and the cleanup paths. [session_fixtures.sh](session_fixtures.sh)
runs with the same Docker fixture mounts as the table tests.
Each valid case sends two independent requests. [session_change.sh](session_change.sh)
also replaces the input between requests, checks retained mapping counts
and stops a session on a truncated last shard or invalid request byte.

### Changing the query on every request

The [mixed-query readers](../../engine/MEMORY.md#experimental-mixed-requests)
use one private pipe per direction for a single trusted caller.
[channel_client.sh](channel_client.sh) demonstrates byte counts, framing
and response termination. Discard all bytes of an incomplete response.
The caller can change predicates, query type, paths and worker schedule
from one call to the next. Retained pages can contain old input bytes.
Do not share these experimental processes between tenants.

Run the session data setup above and the large-key generator below before
the controls. The fixture runner [channel_fixtures.sh](channel_fixtures.sh)
uses the Docker query-test mounts and accepts one reader name.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/large_keys.py >.build/vm-input/large-keys.sha256
"$g" apple bash /scripts/vm/channel_edges.sh
"$g" apple bash /scripts/vm/channel_dense.sh channel-{keys,small,all}
.venv/bin/python benchmarks/vm/channel_sweep.py mixed-check --pilot
.venv/bin/python benchmarks/vm/channel_sweep.py mixed-check --pilot --audit
.venv/bin/python benchmarks/vm/channel_sweep.py mixed-repeat
.venv/bin/python benchmarks/vm/channel_sweep.py mixed-repeat --audit
```

### Reclaimable string storage

The [record reuse comparison](reclaim.py) keeps at most one ZeroLang
session alive. It measures two consecutive passes with a new session
at the start of each block. It charges cleanup to each call and exit
to the last call. Each engine sits in each position once per direction.
The [memory check](free_check.sh) separately inspects the individual
process after each reply and tests syscall success and refusal. It reads
resident, anonymous and LazyFree values from the kernel's smaps file.
These measurements include no query timings. Key pages can retain old
data, so use these readers only with a single trusted caller.

```sh
g=benchmarks/vm/guests.sh
"$g" apple bash /scripts/vm/free_check.sh >.build/free-check.csv
"$g" apple bash /scripts/vm/channel_edges.sh channel-{free,hard,miss}
"$g" apple bash /scripts/vm/channel_dense.sh channel-{free,hard,miss}
for panel in pilot other expanded; do
  tag="reclaim-$panel"
  .venv/bin/python benchmarks/vm/reclaim.py "$tag" "$panel"
  .venv/bin/python benchmarks/vm/reclaim.py "$tag" "$panel" --audit
  .venv/bin/python tests/check_reclaim.py "$tag"
done
```

The [driver](channel_sweep.py) starts one reader at a time, with two
consecutive query lists per reader and six blocks per direction. It
rotates the CLI, a fresh session, three memory layouts and DuckDB
through all six positions. DuckDB stays open for the direction. Whole
list totals include the first reader launch and final shutdown. The
per-query medians include cleanup before the reply. Peak retained memory
is sampled after replies, so zero for the CLI just means it exited.
These comparisons are separate from the standalone release histories.

The [incremental costs](../results/goal/mixed47-legs.md) compare the first
and second requests for the opening query and price each memory change
in matched blocks. Regenerate the report with
`.venv/bin/python benchmarks/vm/mixed_legs.py`. The launch comparison also
includes changes in file caching between lists.

### Three engines on complete passes

[paired_lists.py](paired_lists.py) runs a full query list per engine.
The orders cover all six permutations. Each engine occupies each position
twice and follows each other engine equally often. The second direction
reverses the query sequence. The first round in each direction supplies
warmup answers that must match the saved digests. Set a new tag for each
recording. The audit checks clocks, schedules, per-query outputs, reader
digests, counters and host traces. Results go in `benchmarks/results/goal`.

```sh
driver=benchmarks/vm/paired_lists.py
.venv/bin/python "$driver" list-check control-copy --pilot
.venv/bin/python "$driver" list-check control-copy --pilot --audit
.venv/bin/python "$driver" lists-repeat control-copy --rounds 12
.venv/bin/python "$driver" lists-repeat control-copy --rounds 12 --audit
.venv/bin/python tests/check_paired_lists.py list-check lists-repeat
```

The `control-copy` reader must match v47 byte for byte. Use
`channel-fresh` for a single session per list with setup on the first
request and shutdown on the last. Other readers launch once per query.
The [independent timing check](../../tests/check_paired_lists.py) derives
the gap, geometric mean, summed ratio and pass count from the raw timer
readings. Each pass total is the sum of its timed requests. Argument
preparation, timing counter collection and output checks happen outside
the timer. All medians of ratios use matching passes.

### Comparing two CLI changes directly

Use [compare_lists.py](compare_lists.py) to put two CLI readers in the
same rotation with DuckDB. The first executable takes the place of v47
in the temporary guest copy named `table`. It keeps its own digest.
The script checks that the clock, full-list sequence and checks for
each result are unchanged. It runs both directions of the 18 queries
and of the 14 queries on the last eight shards. Keep these trials out
of the v47 pool. The separate test recomputes both readers' ratios
from the raw CSVs and also replays the original comparison to v47.

```sh
driver=benchmarks/vm/compare_lists.py
.venv/bin/python "$driver" two-candidates direct-index-next direct-lend
.venv/bin/python "$driver" two-candidates direct-index-next direct-lend --audit
.venv/bin/python tests/check_compare_lists.py two-candidates
```

For a check on Mac load and swapping across orders, use the unchanged
v47 control and the accompanying DuckDB run. Each direction has its
own midpoint. The split compares equal numbers of study orders where
possible. The overall scores keep every pass, including those recorded
during heavy swapping. The audit reads only the complete three-engine
studies already used for the [control pool](control_distance.py).

```sh
.venv/bin/python benchmarks/vm/order_pressure.py >.build/orders48.md
.venv/bin/python tests/check_order_pressure.py .build/orders48.md
```

### Queries on the last eight shards

The [14 additional queries](alternate_cases.sh) change columns and
combinations on original files 92–99. Those files are also in the full
release data. Keep these scores separate from the two release panels.
[alternate_check.sh](alternate_check.sh) checks all groups when requested,
verifies descending rank and excludes ties across each top-ten cutoff.
It checks both schedules and saves the input file and output hashes.

```sh
g=benchmarks/vm/guests.sh
"$g" apple bash /scripts/vm/alternate_check.sh v47 >.build/alternate-check.log
cmp .build/alternate-check.log benchmarks/results/goal/alternate47.log
driver=benchmarks/vm/paired_lists.py
.venv/bin/python "$driver" other-check control-copy --alternate
.venv/bin/python "$driver" other-check control-copy --alternate --audit
.venv/bin/python tests/check_paired_lists.py other-check
```

The three untimed diagnostics accept the same identifiers. The profile
uses the original v47 sampler, the byte probe counters cover only primary
scans, and the resource check measures complete worker trees.

```sh
cases='check-pages check-original check-titles check-minor check-country check-visitors check-campaign'
more="$cases check-language check-agent check-prefix check-referer"
"$g" apple env PROFILE=profile47 BASELINE=v47 REPS=14 CASES="$more" \
  bash /scripts/vm/scan_profile.sh >.build/other-profile.csv 2>.build/other-profile.log
.venv/bin/python benchmarks/vm/goal_profile.py v47 .build/other-profile.csv
"$g" apple env REPEATS=4 CASES="$cases" bash /scripts/vm/bank_counts.sh count-tags \
  >.build/other-banks.csv 2>.build/other-banks.err
.venv/bin/python benchmarks/vm/bank_report.py .build/other-banks.csv
"$g" apple env ROUNDS=6 CASES="$more" bash /scripts/vm/goal_resources.sh \
  v47 control-copy stream-direct direct-index >.build/other-fault.csv 2>.build/other-fault.err
.venv/bin/python benchmarks/vm/fault_report.py .build/other-fault.csv
```

For the combined trials, use `BASELINE=direct-index` and
`PROFILE=profile-direct-index`, or the same pair with `-next`
appended. Pass the corresponding baseline as the first argument to
`goal_profile.py`. The sampler adds the same 54 words as the v47
sampler. [The checks](../../tests/check_rank_sampler.py) verify
every entry, its original instruction and return destination, the
eight separate ranking stacks and the shared result-list bounds.

### First occurrences and dictionary references

The [first-count experiment](../../engine/MEMORY.md#experimental-first-occurrences)
compares the original record layout with two compact scalar layouts.
The test-only readers `publish-lost` and `publish-retry` simulate a lost
reservation and a store-exclusive failure. `publish-ghost` deliberately
leaves an abandoned count visible. Its output must fail the comparison.
The remaining three diagnostics must signal the expected error only
when their respective paths execute.

```sh
bash tests/trials48.sh --stage
.venv/bin/python tests/publish_data.py >.build/vm-input/publish.sha256
g=benchmarks/vm/guests.sh
"$g" apple bash /scripts/vm/publish_check.sh
"$g" apple bash /scripts/vm/direct_check.sh publish-{first,sign,dense}
"$g" apple bash /scripts/vm/exact_marker_check.sh publish-{first,sign,dense}
```

The latter two checks use the direct and byte dictionary fixtures
described above. The publication test constructs both input orders,
repeated shards and eight independently compressed shards. Counts
include the empty key for the empty prefix and exclude it for inequality.
It checks the scalar cardinality, all frequencies, the top one and top
seven against DuckDB, including ties.

### Byte loading and exact-key probes

The [PLAIN tests](plain_check.sh) use length words and payloads that end
exactly at a page boundary, disappear early or have a suffix. All three
readers build on the direct-offset experiment. The inline control
keeps the original length check. The other two reserve room for
every remaining length before reading the first one.

[Probe controls](unroll_check.sh) put the first probe at the end of the
primary range, with equal or different tags. [Compact scalar keys](quotient_check.sh)
exercise overlapping ranges, unequal keys with the same quotient, 132
positions and the spill path. They include arbitrary binary strings and
unreferenced dictionary entries. The [dense test](quotient_dense.sh)
checks whether the added private mapping can handle 29,360,138 exact
keys. The ordinary grouping path must still signal a full arena.
The two dense tests use the same 28 files, with distinct expectations.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/plain_data.py >.build/vm-input/plain-audit.sha256
.venv/bin/python benchmarks/vm/quotient_data.py >.build/vm-input/quotient.sha256
"$g" apple bash /scripts/vm/plain_check.sh plain-{cover,early,inline}
"$g" apple bash /scripts/vm/unroll_check.sh
"$g" apple bash /scripts/vm/quotient_check.sh
"$g" apple bash /scripts/vm/quotient_dense.sh
"$g" apple bash /scripts/vm/short_check.sh quotient-{wide,small,spread}
```

See the paired comparisons in [trials48.tsv](trials48.tsv) under
`plain48`, `unroll48` and `quotient48`. Time successful queries only.

### Combining two experiments

Four comparisons run the baseline, both changes independently, both
together and DuckDB in each round. `offsets48` combines direct group
offsets and a secondary range prefetch. `full48` compares recent-pair
reuse and retiring a full log cursor. `joint48` keeps four-byte pair
slots for all four ZeroLang readers while varying initial counts and
private allocation. `stores48` reverses the order of the Snappy copy
halves and separates their paired stores. The [comparison](factors.py) audits each recorded
trial before using the times. Set `trial` to a completed trial tag.

```sh
out=benchmarks/results/goal
trial=offsets48
.venv/bin/python tests/check_factors.py "$trial"
.venv/bin/python benchmarks/vm/factors.py "$trial" "$out" >"$out/$trial-factors.md"
```

Read A with B as the change from B alone to A+B, and B with A as
the change from A alone to A+B. The timing check compares both
orders with the original microsecond rows independently.

Use [repeated_candidate.py](repeated_candidate.py) to compare one
unchanged reader across rotations. Each order has equal weight.
It checks the staged binaries and digests and includes every common
input, including controls. Provide the completed tags in time order.

```sh
.venv/bin/python benchmarks/vm/repeated_candidate.py benchmarks/results/goal \
  reduce-index index48 repeatindex48 stamp48
```

The `combined48` trial adds direct offsets, four-byte log references
and a secondary prefetch in sequence. Verify the original grouped and
composite outputs as well as the test variants that force a full
partition or a single probe path.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
"$g" apple bash /scripts/vm/direct_check.sh direct-index direct-index-next
"$g" apple bash /scripts/vm/reduce_check.sh direct-{index,index-next,small,clash}
"$g" apple bash /scripts/vm/pair_check.sh direct-index direct-index-next
.venv/bin/python tests/check_factors.py combined48
.venv/bin/python benchmarks/vm/increments.py combined48 benchmarks/results/goal
.venv/bin/python benchmarks/vm/absent_data.py >.build/vm-input/absent.sha256
"$g" apple bash /scripts/vm/absent_check.sh
```

The last two commands cover `absent48`. The [fixture writer](absent_data.py)
places a rejected key before every possible eight-lane selection pattern.
Separate short files test the last legal eight-offset load with no
remaining selected values and with one selected value at the very end.
The [checker](absent_check.sh) verifies the complete output for grouped
DISTINCT and composite counts against independent construction and DuckDB.

### Separating operation coverage from ordinary timing variation

Use [reach_report.py](reach_report.py) to check the 18 release queries
and the 14 additional queries in both directions. The five witnesses
match the code of `direct-index-next` up to the first selected operation.
Four witnesses replace one instruction each with a branch that writes a
four-byte marker on standard error and stops. The unchanged fifth reader
must return the full answer. All normal exits must agree with DuckDB and
both stored oracles. A marker always requires status 2 and empty standard
output. The number of markers can vary with worker scheduling.

```sh
out=benchmarks/results/goal
bash tests/trials48.sh --stage
.venv/bin/python tests/check_reach.py .build/runtime-bin
.venv/bin/python benchmarks/vm/reach_report.py paths48
.venv/bin/python benchmarks/vm/reach_report.py paths48 --audit
.venv/bin/python tests/check_matched_effects.py paths48 alternate-control47
.venv/bin/python benchmarks/vm/matched_effects.py paths48 alternate-control47 >"$out/matched48.md"
```

Append any completed full-list tags to the last two commands. Each
comparison checks the original signatures, splits the queries by the
operations seen on the **untimed** combined reader, then recomputes
elapsed and CPU ratios, 2× counts and savings within every pass.
This holds the subsets fixed even when comparing identical executables
or the reader without a second prefetch. The queue check is distinct
from reaching the second prefetch. A separate run cannot establish the
path taken by every individual timed call. Report all subsets and both
orders. Neither the CPU counters nor the identical-reader measurements
are used to adjust the times.

### Consecutive byte values

[adjacent_keys.py](adjacent_keys.py) reads the V1 page headers and
checks the original PLAIN counts, sizes and empty strings against
`key-inventory.csv` on all 100 files. It compares each nonempty byte
array to the preceding physical value and to the preceding nonempty
value on that page. The comparison also covers six other columns on
the last eight files. Run this separately from guest timings.

```sh
out=benchmarks/results/goal
.venv/bin/python benchmarks/vm/adjacent_keys.py --check
.venv/bin/python benchmarks/vm/adjacent_keys.py >"$out/adjacent48.csv"
.venv/bin/python benchmarks/vm/adjacent_keys.py "$out/adjacent48.csv" >"$out/adjacent48.md"
```

The three neighboring-key experiments keep PLAIN byte addresses
inside the existing queue. Check the fixtures before `neighbor48`.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/neighbor_data.py >.build/vm-input/neighbor.sha256
"$g" apple bash /scripts/vm/neighbor_check.sh
"$g" apple bash /scripts/vm/publish_check.sh neighbor-{set,wide,all}
"$g" apple bash /scripts/vm/plain_check.sh neighbor-{set,wide,all}
```

The fixture oracle derives all group counts directly from the generated
binary payloads. It checks them against DuckDB before checking the
reader. The queue must reset when it holds 16 keys. A test with 9,401
different counters forces a conflict in the 8,192-entry private cache.
A forced split checks the count overflow path, and an incorrect reader
that ignores vector mismatches must give a wrong result on both codecs.

### Composite counter locality

The two-location trials and the doubled direct map share an input and
engine schedule with v47 and DuckDB in `counter48`. The 15-page input
has one repeated pair per page. In the forced-collision reader, a
second hit or a direct update on that input would indicate a stale cell.
The one-, two- and three-pair controls separately force both events.

```sh
g=benchmarks/vm/guests.sh
out=benchmarks/results/goal
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/counter_data.py >.build/vm-input/counter.sha256
"$g" apple bash /scripts/vm/counter_check.sh
"$g" apple bash /scripts/vm/counter_counts.sh >"$out/counter48-events.csv" 2>"$out/counter48-events.err"
.venv/bin/python benchmarks/vm/counter_report.py "$out/counter48-events.csv" >"$out/counter48-events.md"
```

The separate instrumented readers count selected composite occurrences,
flushes, primary conflicts and completed direct updates. Every iteration
also verifies the top ten result and the independent DuckDB row count.
The comparison between a larger table and a second possible location
uses the same 32 KiB capacity. The smaller pair layout uses 16 KiB.

#### Adjacent byte groups with different measures

`groupneighbors48` compares `stream-direct` with a disabled marker
control and two readers that check adjacent selected byte keys. A
match reuses the previous resolved group inside a single 16-entry
queue. Every position still receives its own destination. The
subsequent integer column can contain different values or NULLs.

```sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/adjacent_group_data.py >.build/vm-input/adjacent-group.sha256
benchmarks/vm/guests.sh apple bash /scripts/vm/adjacent_group_check.sh
benchmarks/vm/guests.sh apple bash /scripts/vm/direct_check.sh adjacent-off adjacent-wide adjacent-all
```

Each oracle checks a digest computed from the generated rows before
checking the reader. Compare every grouped DISTINCT result, including
zeroes. For composite counts check every place through 64 and allow
any complete row tied at the cutoff. A deliberate vector mismatch
error must lose groups. A separate 33-page input places repeated keys
only at adjoining page boundaries. Reusing their addresses is an error.

#### Snappy copy dependencies

Use the first row group of each sampled column on shards 0 and 99.
The command inventory stops at a page boundary. It measures adjacent
source and destination byte ranges. It cannot diagnose a processor
stall from an overlap alone. See the timed `follow48` and `stores48`
comparisons for the actual cost of changing the instruction order.

```sh
out=benchmarks/results/goal
.venv/bin/python benchmarks/vm/snappy_neighbors.py >"$out/copy48.csv"
.venv/bin/python tests/check_snappy_neighbors.py "$out/copy48.csv"
.venv/bin/python benchmarks/vm/snappy_neighbors.py "$out/copy48.csv" >"$out/copy48.md"
```

#### Secondary prefetch and order controls

`direct-index-quiet` and `direct-index-next` differ only at instruction
12203. Both request the primary slot and calculate the same secondary
address. The former executes a no-op at the second prefetch. Compare
them with v47, another copy of v47 and DuckDB on the full 18 queries,
this time rotating all five engines within each query. The independent
checks verify the raw microsecond totals and the two overlapping
splits of the query set. Each split covers exactly 18 queries.

```sh
out=benchmarks/results/goal
bash tests/trials48.sh --stage
.venv/bin/python tests/check_hint_effect.py
.venv/bin/python benchmarks/vm/trial_orders.py quiet48 "$out"
.venv/bin/python tests/check_factors.py quiet48
.venv/bin/python tests/check_hint_effect.py quiet48
.venv/bin/python benchmarks/vm/hint_effect.py quiet48 >"$out/quiet48-comparison.md"
```

The complete-list analysis compares v47 and its trial in each
relative position. It uses `paths48` to identify the six queries
reaching one or more of the three changes. The other twelve provide
a control within each list. The script accepts additional CLI trials
with the same operation coverage. All passes stay in the original
reports regardless of the order effect.

```sh
tags=(controllists47 directlists48 prefetchlists48)
.venv/bin/python tests/check_pass_positions.py "${tags[@]}"
.venv/bin/python benchmarks/vm/pass_positions.py "${tags[@]}" >"$out/positions48.md"
```

The dashboard pools the v47 controls from every audited full comparison
and rebuilds the linked query breakdown each time. An identical copy
counts only in its own trial column. Cross-check the breakdown from
the independent guest resource logs after adding a list.

```sh
.venv/bin/python tests/check_control_distance.py
.venv/bin/python benchmarks/vm/control_distance.py | cmp - "$out/distance48.md"
```

#### Paired Snappy transfer widths

`widths48` runs three readers with earlier access to the second tag.
The control keeps the full 64-byte transfers. The others use 16 bytes
for lengths up to 16, or 32 bytes up to 31. Longer commands use the
full width for both transfers. The 31 limit fits the conditional compare
immediate. Zero in the length table still transfers control to the
original scalar decoder. Every old offset and prefix check remains.

```sh
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/window_data.py >.build/vm-input/window.sha256
benchmarks/vm/guests.sh apple bash /scripts/vm/window_check.sh
```

The generated data forces both sides of the size tests and both
command positions, self-overlap, legal cross-command references and
malformed distances. Compare all output bytes to construction, Arrow
and DuckDB. A deliberately short transfer must lose a byte at length
17. The previous withdrawn experiment called `window48` concerns
pair cache admission. Its original timing files remain untouched.

#### Process startup and short requests

The three `launch-*` probes expose startup and protocol costs only.
They share the original argument lists, monotonic timer and result
sink. The same driver runs the working v47 and fresh-session readers
and DuckDB on a separate set of 18 small counts. Each direction
contains four repetitions of every order. Validate setup, all counts,
all argument lengths and the whole sequence before comparing totals.

```sh
out=benchmarks/results/goal
bash tests/trials48.sh --stage
.venv/bin/python benchmarks/vm/counter_data.py >.build/vm-input/counter.sha256
read -ra keys < <(cut -d' ' -f3- "$out/freshlists47-config.txt")
benchmarks/vm/guests.sh apple bash /scripts/vm/launch_cost.sh "${keys[@]}" >"$out/calls48.csv" 2>"$out/calls48.err"
.venv/bin/python benchmarks/vm/launch_cost.py "$out/calls48.csv" >"$out/calls48.md"
```

### Whole lists, immediate repeats and history

The [local dashboard](../../PROGRESS.html) shows the installed reader
in every verified three-engine comparison by default. Selecting a
trial restricts both readers to rounds where they faced the same
DuckDB calls. Standalone shows two separate two-engine studies per
reader. A and C run forward, B and D in reverse. Select a reader,
then a point for individual query times or a query to trace through
the whole sequence. The other 14 are a separate test on different
columns. The [standalone driver](other_sweep.py) checks that only
the source and query setup change in the shell timer. Both panels
include two studies for each reader, and the reader in the middle
of the four studies runs twice in succession. Avoid comparing
readers as if their independent DuckDB timings were paired.

The timing programs create evidence once per tag. For fresh runs use
new tags in all commands, omitting `--audit` on the first invocation.
Reconstruct the two-reader report in the original order. Keep the
three-engine double calls in their own analysis. Match the same
query in both directions before computing medians and retain both
attempts when totaling a pass.

```sh
out=benchmarks/results/goal
for spec in 'soloFirst47 v47' 'soloFirst48 direct-index-next' \
            'soloNext48 direct-index-next' 'soloNext47 v47'; do
  .venv/bin/python benchmarks/vm/workload_sweep.py $spec --rounds 8 --audit
done
.venv/bin/python benchmarks/vm/solo_summary.py soloFirst47 soloFirst48 soloNext48 soloNext47 | cmp - "$out/solo48.md"
.venv/bin/python benchmarks/vm/other_sweep.py otherSolo48 --audit
.venv/bin/python tests/check_other_sweep.py otherSolo48
.venv/bin/python benchmarks/vm/adjacent_reads.py twicecontrol48 control-copy --rounds 6 --audit
.venv/bin/python benchmarks/vm/adjacent_reads.py twiceprefetch48 direct-index-next --rounds 6 --audit
.venv/bin/python tests/check_adjacent_reads.py
.venv/bin/python tests/check_adjacent_reads.py twicecontrol48 twiceprefetch48
.venv/bin/python benchmarks/vm/repeat_effects.py twicecontrol48 twiceprefetch48 | cmp - "$out/repeat-effects48.md"
.venv/bin/python benchmarks/vm/alternate_trials.py fieldhint48 control-copy direct-index-quiet direct-index-next --audit
.venv/bin/python benchmarks/progress.py
.venv/bin/python tests/check_progress.py
.venv/bin/python tests/check_progress_note.py
```

Rebuild after any new comparison or template edit. While a timing run
is in progress, `--note-only` with `--note KIND TITLE TEXT` and an
optional `--source FILE` updates the journal and the same HTML file.
This checks the existing template and journal, and preserves all
published observations. Source paths are relative to the results
directory. [Distance](control_distance.py) uses the median of whole-pass
ratios to estimate the percentage time cut, and the sum of per-query
median times to compute the millisecond shortfall.

### Skew, small dictionaries and page ownership

[Worker schedules](field_schedules.py) vary query direction and
file direction independently. Each treatment uses the same baseline
binary and equivalent DuckDB outputs. The worker clock runs separately
from timed calls. [Scalar page lending](lend_check.sh) and
[grouped page lending](share_check.sh) test Snappy V1 PLAIN pages
after a worker retires. The latter shares the owner's row offsets.
The owner consumes measures only after checking the last child.
The tracing readers have separate names. Neither the 24-byte event
writes nor the intentionally wrong controls enter the timing loop.
The [pair test](match_check.sh) checks both the byte-key address and
all bits of the measure before reusing a private count.

```sh
g=benchmarks/vm/guests.sh
out=benchmarks/results/goal
bash tests/trials48.sh --stage
for family in lend share match; do
  .venv/bin/python "benchmarks/vm/${family}_data.py" >".build/vm-input/$family.sha256"
  "$g" apple bash "/scripts/vm/${family}_check.sh"
done
.venv/bin/python benchmarks/vm/field_schedules.py fieldschedule48 --audit
for family in lend share; do
  "$g" apple env REPEATS=4 bash "/scripts/vm/${family}_counts.sh" >".build/$family.csv" 2>".build/$family.err"
  .venv/bin/python "benchmarks/vm/${family}_summary.py" ".build/$family.csv"
done
```

### Payload comparison, hashing and transfer order

The three `joined-*` images use the same offsets, grouped reducer
and prefetch as `direct-index-next`. One takes a reduction over two
overlapping 16-byte spans, another checks four at a time when the key
is long enough, and the third accumulates all differences until the
final block. The [mutation tests](joined_check.sh) force equal tags
and identical starting positions. A partial-key reader must lose
groups under both schedules. This is an equality experiment independent
of the [prefix reuse estimate](key_fragments.py).

The [record sampling audit](record_work.py) matches each profile
to its executable, sampler and output digests. It splits samples
at the unused tail store from the actual vector copy loop.
The [scalar comparison](fused_effects.py) measures the incremental
change of adding each optimization to the combined reader using
the same rounds. Run both from the project root.

```sh
.venv/bin/python benchmarks/vm/record_work.py | cmp - "$out/record-work48.md"
.venv/bin/python benchmarks/vm/fused_effects.py fused48 | cmp - "$out/fused48-effects.md"
```

The [copy tests](move_check.sh) use the same five batches to exercise
the store immediately before a new key is published. They compare
descending and ascending pairs, with and without a non-temporal hint,
and detect a missing last pair. A separate allocation test includes
1 MiB keys, new reservation boundaries, NULLs and top-K results.

The [byte hash probes](stripe_check.sh) check scalar fallback,
structured counters and both schedules for the optional hardware
checksum loop. The starting-slot counts in [the distribution
study](../results/goal/stripe48-buckets.md) measure clustering alone.
Timed counts use the same six independent structured inputs as the
scalar folding experiment. Always compare full keys on a tag hit.
The [two-source](sources_check.sh) Snappy test and
[partition append](append_check.sh) tests change the transfer order
and preserve the checked logical limits.

The [block test](block_check.sh) uses the existing Snappy window
fixtures. It checks the two command positions independently and
detects a store missing the last 16 bytes. All three experiments
retain v47's bounds checks and copy width. They compare a four-vector
store, a matching load, and an update of the destination during the
store. Run the [complete window test](window_check.sh) separately for
all length combinations, edges and invalid encodings.

```sh
for family in sources lanes fold stripe; do
  .venv/bin/python "benchmarks/vm/${family}_data.py" >".build/vm-input/$family.sha256"
done
.venv/bin/python benchmarks/vm/key_fragments.py --check
for family in fused append sources joined lanes fold stripe block move; do
  "$g" apple bash "/scripts/vm/${family}_check.sh"
done
"$g" apple bash /scripts/vm/reservation_check.sh move-{tail,head,stream}
"$g" apple bash /scripts/vm/window_check.sh block-{store,both,step}
.venv/bin/python benchmarks/vm/stripe_report.py .build/stripe-buckets.csv "$out/fold48-buckets.csv"
.venv/bin/python benchmarks/vm/fold_study.py structured48 --audit
.venv/bin/python benchmarks/vm/fold_study.py structuredStripe48 --readers stripe-plain stripe-simple stripe-dual --audit
```

The [diagnostic manifest](trials48.tsv) fixes the baseline, readers,
number of rounds and query set for each experiment. Use
`.venv/bin/python benchmarks/vm/trial_orders.py TAG "$out" --audit`
to check a completed diagnostic. The [alternate driver](alternate_trials.py)
uses all 14 other queries and v47 each time. Its candidate labels keep
the same meaning in reverse order.

### Scaling and combined worker changes

The [width study](crew_sweep.py) uses four, six and eight producers
within the same eight-CPU guest. A warm DuckDB CLI verifies its thread
limit before each query. Setup and output checks are outside the timer.
Each six-round block balances position and each possible pair of
distinct consecutive engines within rounds. The second direction
reverses the complete sequence. The first comparison uses DuckDB at
the corresponding width and the second holds DuckDB at eight.
This study records repeated queries and makes no whole-pass claim.
Use a fresh tag to measure and the original tag with `--audit` to verify.

```sh
bash tests/trials48.sh --stage
"$g" apple bash /scripts/vm/crew_check.sh
.venv/bin/python benchmarks/vm/crew_sweep.py crewtest48 --pilot
.venv/bin/python tests/check_crew_sweep.py crewtest48 --pilot
.venv/bin/python benchmarks/vm/crew_sweep.py crew48
.venv/bin/python tests/check_crew_sweep.py crew48
"$g" apple bash /scripts/vm/lend_check.sh direct-lend direct-pages
```

The [width fixtures](crew_check.sh) use the same checked data as the
group handoff test. Required and optional keys have separate small
files. The [scalar checks](lend_check.sh) first compare the known
counts with DuckDB. The final case pairs a required key with optional
keys and requires every reader to reject that schema mismatch.
The manifest entry `blendhelper48` measures the four combinations of
the direct reader and one helper. The entry `manyhelper48` holds the
reader constant while varying the maximum number of helpers.

For the [second standalone series](other_sweep.py), the tag
`otherRepeat48` fixes its separate files. Rebuild the comparison
from both sets of original timings and load snapshots with
`.venv/bin/python benchmarks/vm/standalone_pressure.py`. It checks
both campaigns before reporting per-order load ranges and the
number of directions above half of DuckDB time for each query.
The dashboard calls the second series Other 14b. Neither series
drops runs when load spikes.

### Separating extra workers from other changes

[helper_effects.py](helper_effects.py) checks the four readers in
each measured order against their driver signatures. The first study
crosses the direct reader and one helper. The second compares one
with up to three helpers on that reader. The repeat replaces only the
other 14 fields. It reuses the same diagnostic calls. Do not count
those calls twice.

```sh
.venv/bin/python benchmarks/vm/helper_effects.py blend
.venv/bin/python benchmarks/vm/helper_effects.py blend --repeat
.venv/bin/python benchmarks/vm/helper_effects.py many
```

Pass complete three-engine study names to
[helper_passes.py](helper_passes.py). It audits each paired list
and uses [the independent counters](../results/goal/lend48-work.md)
to group the queries. A helper can arrive after the last available
page, so the groups describe the earlier instrumented calls. Timing
includes all queries whether or not workers helped.

### Memory and long-lived connections

The [idle memory study](../../engine/MEMORY.md#inheritance-of-unused-record-memory)
measures the extra copies after a process forks without sharing its
address space. The [scratch study](../../engine/MEMORY.md#bounded-reuse-of-decoder-scratch-between-requests)
keeps selected decoder bytes. The [log study](../../engine/MEMORY.md#a-reusable-shared-log-for-grouped-distinct)
keeps pages used to collect grouped DISTINCT pairs. The readers
always reopen the input and compute every answer again. A process
can retain old bytes. Use only a single trusted client.

Run the controls in the Apple guest after staging the readers.
The reservation check reads kernel policy and reduces the address
space limit in a child process. It never changes guest settings.
The checks with injected faults require both the expected status and
the correct number of complete replies.

```sh
g=benchmarks/vm/guests.sh
bash tests/trials48.sh --stage
"$g" apple bash /scripts/vm/pool_reserve.sh
"$g" apple bash /scripts/vm/pool_check.sh >.build/pool-check.csv 2>.build/pool-check.err
"$g" apple bash /scripts/vm/log_check.sh >.build/log-check.csv 2>.build/log-check.err
```

Use [request_sweep.py](request_sweep.py) for two consecutive passes
per session with four experimental readers, v47 and DuckDB. Set
`--readers` to the four names after DuckDB and v47 in the saved
`-readers.txt` when auditing a different combination. The default
uses the idle variants. The [repeat comparison](load_repeat.py)
matches every seat, pass and query in the two original studies.
It keeps the DuckDB measurements from each study separate.

[session_changes.py](session_changes.py) measures each specified
change against the reader that lacks it. It checks each direction
and separates first and second passes. Invoke it with `pool`,
`resident`, `borrow` or `log` after the corresponding two full
studies finish. Run `tests/check_session_changes.py` with the same
name to verify the ratios against the original reports.

During timing, adding `--include-sessions` to a dashboard
`--note-only` update audits and includes newly completed session
studies. It reuses the previously published results and ignores
partial runs. A full dashboard refresh rechecks every study.

```sh
.venv/bin/python benchmarks/vm/request_sweep.py idleRepeat48 expanded --audit
.venv/bin/python tests/check_reclaim.py idleRepeat48
.venv/bin/python benchmarks/vm/load_repeat.py
```

[connected.py](connected.py) gives each engine one open connection
for a direction. Launch, warmup and shutdown are reported separately.
Each direction changes which engine goes first, reverses query order
relative to the other direction and uses the same measured calls
for both engines. Run a short trial under an unused tag before the
two full panels. Compare with the CLI results separately.

```sh
.venv/bin/python tests/check_connected.py
.venv/bin/python benchmarks/vm/connected.py fresh-check channel-fresh pilot --rounds 4
.venv/bin/python benchmarks/vm/connected.py fresh-check channel-fresh pilot --rounds 4 --audit
.venv/bin/python tests/check_connected.py fresh-check
```

Use [session_pool.py](session_pool.py) to audit all completed two-pass
studies that include `channel-idle`. It includes the original high-load
run and its repeat. A narrower comparison uses just studies that also
include `channel-next`. Forward and reverse stay paired by block.

```sh
.venv/bin/python benchmarks/vm/session_pool.py >.build/session-pool48.md
.venv/bin/python tests/check_session_pool.py .build/session-pool48.md
.venv/bin/python tests/check_session_example.py
```

### Additional shards after choosing a reader

[sample_lists.py](sample_lists.py) freezes the executable digest,
arguments, shard lists, drivers, order and number of rounds. Choose
the reader using earlier studies. Set `reader` to the name of that
staged CLI executable, `session` to the chosen changing-query
executable and `tag` to an unused name before running. Freeze
both executables before either test. Keep the selection files
unchanged for any rerun.

```sh
.venv/bin/python tests/check_sample_lists.py
.venv/bin/python tests/check_sample_open.py
driver=benchmarks/vm/sample_lists.py
live=benchmarks/vm/sample_open.py
.venv/bin/python "$driver" "$tag" --selection "$tag" --choose "$reader"
.venv/bin/python "$live" "$tag-live" --selection "$tag" --choose "$session"
.venv/bin/python "$driver" "$tag" --selection "$tag"
.venv/bin/python "$driver" "$tag" --selection "$tag" --audit
.venv/bin/python "$live" "$tag-live" --selection "$tag"
.venv/bin/python "$live" "$tag-live" --selection "$tag" --audit
.venv/bin/python tests/check_sample_open.py "$tag-live"
```

The adjacent and spaced sets do not overlap each other or the
last eight shards. All are part of the original 100 shards, so
this checks sensitivity to the subset and the selected columns.
Each new set has its own DuckDB answers. Top-ten tests include
all groups above the cutoff and check the membership and counts
of ties without imposing an extra sort on either timed engine.

The [long-lived comparison](sample_open.py) rechecks the complete
CLI evidence before opening a connection. It requires matching file
hashes, row counts, answers and tie sizes. A fresh reference includes
two schedules for each CLI and an independent DuckDB result. The
reader and DuckDB stay open for one warmup and 12 passes in each
direction, using the same [timing loop](connected.sh) as the first
connected tests. A separate [fixture](sample_open_fixture.sh) uses
generated small files to exercise both unique and tied cutoffs.

### Estimates for exact top K

[Page replay](topk_bounds.py), [a K+1 proof](rank_proof.py) and
[protection by key length](rank_lengths.py) are offline analyses.
They use DuckDB and the original shards to check an exact ranking.
They charge replays or retries and estimate changes in memory
traffic. These estimates do not contribute to any timing metric.

```sh
.venv/bin/python tests/check_topk_bounds.py
.venv/bin/python tests/check_rank_proof.py
.venv/bin/python tests/check_rank_lengths.py
.venv/bin/python benchmarks/vm/rank_lengths.py >.build/length.csv
.venv/bin/python benchmarks/vm/rank_lengths.py --report .build/length.csv
```
