# Integer DISTINCT reducer launch

The first large host-mount comparison uncovered an intermittent rejection
on the eight-shard UserID DISTINCT control. The same command succeeded on
the guest-local copy. Repeating each case 12 times per archived reader on
the Apple host mount gave the following counts. These are failure counts,
not timed measurements. Every successful answer matched v32.

| Reader | UserID status 2 | SearchPhrase status 2 |
|---|---:|---:|
| v32 | 0 | 0 |
| v34 | 0 | 0 |
| v36 | 0 | 0 |
| v37 | 10 | 0 |
| v38 | 12 | 0 |
| v40 | 11 | 0 |

The [diagnostic executable](../../../experiments/trap-exit.hex) preserved
the failed clone return in X26, or the last bad child status on a failed
wait. It dumps X0–X30 and a zero word in binary to stderr only on rejection.
One failed launch showed X20 = 0, X22 = 8 and X26 = −12. No reducers had
started. Eight producer slots were complete. Linux had returned ENOMEM.
The original private clone duplicated the memory layout of eight scans,
each retaining up to 656 MiB of virtual scratch. Physical residency can
be far smaller. We did not establish which kernel allocation failed.

To look for the intermittent rejection on a provisioned Apple guest, run
from the project root. This diagnostic is based on the old, affected v40.
Its frequency depends on system load.

```sh
.tools/zero pack --file experiments/trap-exit.hex --out .build/runtime-bin/trap-exit --executable
benchmarks/vm/guests.sh apple bash -ec '
  tmp=$(mktemp -d)
  cp /binset/trap-exit "$tmp/reader"
  for i in {1..30}; do
    if ! "$tmp/reader" UserID nn 0 % "+@" /host/hits/[0-7].parquet 2>"$tmp/failure"; then
      od -An -v -tx8 -w32 "$tmp/failure"
      break
    fi
  done'
```

## Decision

After the producer barrier, reuse a stack only if its creator shared the
address space. Reserve a reduction slot for the coordinator. If a launch
fails, active reducers and the coordinator can claim all outstanding
partitions. Merge every producer subtotal after checking each launched
reducer. Reuse retired scratch or replay in the shared set if allocating
scratch fails. See the [ownership map](../../../engine/MEMORY.md) and
[static checks](../../../tests/check_reuse.py).

[Measured controls](reuse-id.md) reached 2.95× DuckDB on all 100 shards.
The deliberate skew case still favored DuckDB. [Forced checks](set-reuse-reducer.log)
cover missing stacks, failures on the first or third launch, no private
scratch, partition overflow and local collisions. Across two schedules
and two mounts, 96 positive runs matched. All 96 late child failures
returned status 2 without emitting a subtotal.

The first storage probes [without](mount-advice-apple.log) and
[with a private read buffer](mount-apple-fixed.log) stopped at this
rejection. The earliest [buffer experiment](mount-apple.log) also missed
a dictionary offset relocation. An early [reducer trial](reuse-first.log)
requested an unstaged raw control. None of these incomplete runs contributes
to a release score.
