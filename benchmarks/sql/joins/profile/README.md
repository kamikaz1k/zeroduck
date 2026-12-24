# Reproduce the slower-join investigation

[Findings](../../../results/sql-join-profile/README.md) · [Native samples](../../../results/sql-join-profile/profile.md) · [Original harness](../../README.md#repeat-the-sql-joins)

## Audit the archive

Run from the repository root with normal Python assertions enabled.
The first command uses just the standard library. It verifies the measured
engine identities, SQL and answer digests, host records, complete round
schedules, aggregate numbers, sample counts and local proof summaries.
The second also checks the numbers in the dashboard and report.

```sh
python3 -B benchmarks/sql/joins/profile/report.py
python3 -B tests/sql/check_report.py
```

The JSON file is derived from the checked CSV and log files.
`report.py --table` prints the 18-row results table.
`report.py --write` updates the archived summary after a deliberate evidence
change. A fresh measurement belongs in a separate directory.

## Build and check the prototypes

Use the [ZeroLang and validation tools](../../../../verification/README.md)
and the [SQL join setup](../../README.md#repeat-the-sql-joins). The following
commands do not change which reader the CLI uses.

```sh
bash tests/sql/layout.sh --stages
p=benchmarks/sql/joins/profile
b=$(mktemp -d .build/join-profile.XXXXXXXX)
bash "$p/build.sh" "$b"
.venv/bin/python -B "$p/check.py" "$b" > "$b/layout.log"
grep -E '^[0-9a-f]{64} ' "$b/layout.log" | diff - benchmarks/results/sql-join-profile/readers.txt
.venv/bin/python -B "$p/emulate.py" "$b"
.venv/bin/python -B "$p/prove.py" "$b" "$b/proofs.json"
for seed in 93811 271828; do
  .venv/bin/python -B tests/sql/check_joins.py --apple --reader "$b/buffered-policy" --seed "$seed"
done
```

[build.sh](build.sh) composes complete hand-written ZeroLang words and
packs them using `zero pack`. The experimental binaries are Linux AArch64
executables. [check.py](check.py) checks the changed instruction positions,
control transfers, ELF bounds, registers and temporary storage. It pins
the original reader and checks the 24 previously proved byte ranges in
the main candidates. [emulate.py](emulate.py) uses a local ARM64 emulator.
[prove.py](prove.py) needs the pinned prover with Z3 and Bitwuzla. See
[proof boundaries](../../../results/sql-join-profile/README.md#correctness-and-limits).

## Repeat the timed comparisons

Start the [persistent Apple Linux guest](../../README.md#repeat-the-sql-joins)
with its verified data. Allow space for the 60 additional Parquet files
on host and guest. To repeat a row, call the function below with the four
columns in order. Use a new output directory each time.

```sh
run_join_comparison() {
  local previous=
  if [ "$2" != none ]; then previous="$b/$2"; fi
  SQL_READER="$b/$1" HASH_READER="$previous" \
    bash benchmarks/sql/joins/run.sh "$b/$1-$2-$3-$4-runs" "$3" "$4"
}
run_join_comparison buffered-policy files 12 cases
run_join_comparison buffered-policy none 12 cases
```

| Candidate | Comparison | Rounds per order of queries | Suite | Archived trial |
|---|---|---:|---|---|
| groups | files | 12 | cases | claims |
| files-codec | files | 12 | cases | decoder-only |
| groups-codec | groups | 12 | cases | codec |
| groups-codec | files | 12 | cases | combined |
| buffered-policy | files | 12 | cases | policy |
| buffered-policy | none | 12 | cases | repeat |
| groups-codec | files | 6 | holdout | holdout |
| buffer | groups-codec | 6 | holdout | buffer |
| buffered-policy | files | 12 | holdout | check-extra |
| groups-codec | files-codec | 6 | profile-layout | layout |
| masked | groups-codec | 6 | profile-filtered | filtered |
| compare | buffered-policy | 6 | profile-scalar | scalar |
| skip | buffered-policy | 12 | profile-scalar | skip |
| sampled | buffered-policy | 12 | profile-filtered | sampled |
| sampled | buffered-policy | 12 | profile-skew | skew |
| sampled | buffered-policy | 12 | cases | switch |

The file selector `@N` only exists in the layout sweep. It means the first
N paths, cycling in order when N exceeds the original list. The two engines
see the same paths and repetitions. [panels.py](panels.py) computes the
answer hashes with host DuckDB before the guest is timed. The guest also
compares full CSV output with its own DuckDB in every round.

## Record fresh profiles

These two profiles run separately from the timed comparisons. Keep the
same `b` from the build commands. The script uses a private temporary
directory within the guest and checks the fixture hashes before starting.

```sh
set -eu
mkdir -p .build/vm-input
benchmarks/vm/guests.sh apple bash /scripts/sql/check_inputs.sh > "$b/inputs.log"
stage=$(mktemp -d .build/vm-input/profile-joins.XXXXXXXX)
chmod 755 "$stage"
.venv/bin/python benchmarks/sql/joins/fixtures.py "$stage" > "$stage/fixtures.sha256"
.venv/bin/python benchmarks/sql/joins/holdout.py --manifest > "$stage/holdout.tsv"
cp "$b"/{groups,files}-{time,pc} "$b"/{old,new}-column "$stage/"
for kind in sample column; do
  mkdir "$b/$kind"
  columns=0
  flags=()
  if [ "$kind" = column ]; then columns=1; flags=(--columns); fi
  .venv/bin/python -B benchmarks/vm/host_trace.py "$b/$kind/host.csv" profile \
    benchmarks/vm/guests.sh apple env COLUMNS_ONLY="$columns" bash \
    /scripts/sql/joins/profile/collect.sh "/inputs/${stage##*/}" 16 \
    > "$b/$kind/raw.txt" 2> "$b/$kind/profile.log"
  .venv/bin/python -B "$p/decode.py" "$b/$kind/raw.txt" "$b/$kind" 16 "${flags[@]}"
done
```

`sample` compares whole-file and row-group sharing with the original
decoder. The clock and program counter probes run in separate passes.
`column` keeps shared row groups and compares decoders with X19 tags.
Interpret the descriptor only inside the Snappy routines. The clock
markers record process IDs to associate workers with a statement and
never record keys or measure values. The CSV archive keeps relative
timestamps and coalesced program-counter counts. The output and staging
directories created here are disposable after the run.
