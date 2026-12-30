# How a remote query finishes

[Run it](../../../benchmarks/remote_stream/README.md) ·
[Memory map](../../MEMORY.md#remote-index-to-streaming-sql) ·
[Results](../../../benchmarks/results/remote_stream/README.md) ·
[Checks](../../../verification/README.md#remote-streaming-and-pin-checks)

An index can tell us about the first match long before we know how many
files match. The original [local reader](../stream/README.md) expects a
file count up front. The remote reader accepts a closing count instead.
It also tells the host when it is safe to remove each temporary file.
That lets a query start without enumerating all candidates, even when
the final SQL result needs a global ordering.

## Two cooperating ZeroLang programs

[source.sh](source.sh) starts with the streaming SQL source. Each patch
specifies the expected old word, its replacement and its absolute word
position in the image. The build fails if the base moves. The planner
also includes the existing [index code](../../index/README.md).
Run `bash engine/sql/remote/build.sh --check` from the repository root
to pack both and verify their layout and proof digests.

* [The planner](plan.hex) binds the statement against the fixed schema
  and processes arbitrarily many selection and byte-range frames up to
  the plan's cumulative limits. The file ordinal and remaining byte
  and request budgets survive intervening directory probes.
* [The reader](reader.hex) parses the same SQL and rechecks its filter
  on the projected Parquet. All the files contribute to one running
  aggregate. Grouped counts share the local spill and ranking code.
* The [host transport](../../../benchmarks/remote_stream/query.py)
  checks the receipt and range identities, walks the selected pages,
  passes descriptors to the planner and serves the projected files.
  It handles no intermediate SQL answers. The two guest processes
  receive no storage credentials.

## What crosses the pipes

All binary integers are little-endian. [runtime.py](../../../benchmarks/remote_stream/runtime.py)
implements the host side of both conversations.

The planner first accepts one schema witness, returns a signed 32-bit
key and projection code, then checks the receipt identity and limits.
The pinned path requires an exact match and disables waiting for newer
coverage. Subsequent headers contain a 32-bit operation and a 32-bit
record count. The absolute limit is 16,384 records per message.

| Operation | Input | Reply |
|---|---|---|
| 5 · decide once | No predicted wait | Continue immediately |
| 2 · directory or posting | Inclusive pair of signed 32-bit key bounds | One keep byte per interval |
| 4 · group | 64-bit mask, 32-bit slot and provenance | One keep byte per group. Mandatory groups always pass. |
| 6 · ranges | File ordinal, group, object length, start and exclusive end, all 64-bit | Number of ranges, then 64-bit triples of file, start and exclusive end |
| 7 · finish | Zero records and EOF | Total planned bytes and remaining read allowance |

One range frame contains complete files in increasing ordinal order.
The host verifies the file identity, range order and coverage before
using a result. No queue crosses a frame boundary. A frame can cover
up to 64 files, each containing at most 64 groups.

The reader accepts one absolute guest path per line. After a file
contributes and its mapping is released, the reader replies with the
one-based 64-bit number of files consumed. The host checks this value
before releasing a file slot. An acknowledgement says nothing about
the success of the remaining query.

After the planner succeeds and every acknowledgement arrives, the host
sends `!N` followed by a newline and EOF. The reader checks the closing
count before it merges and emits CSV. A true index miss uses one trusted
empty fixture for the schema and SQL empty-set rules. Missing metadata
or a failed GET can never trigger this shortcut.

CSV goes to a quota-limited private spool. Only a successful exit with
matching file and resource counters allows the CLI to copy it to stdout.
Any earlier failure discards the spool. A retry starts at the original
receipt with fresh aggregate state.
