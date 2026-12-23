# Separating string decoding and grouping

**Use row groups for the four-file projections.** File scheduling leaves
four of the eight workers without a file. On the 100-file reports, keep
file scheduling. The [previous comparison](../filtered-groups/README.md)
found that repeatedly reading those footers outweighed the benefit.

## Results

Each projection contains four million rows. The table shows dense
selections on Snappy data staged in a Linux volume. Times are warm median
milliseconds. The DuckDB column is from the row-group comparison. Each
schedule has its own paired DuckDB run in the raw tables.

| Operation | File scheduling | Row groups | DuckDB 2.0.1 |
|---|---:|---:|---:|
| URL count | 58.99 | 31.01 | 49.58 |
| Title count | 130.55 | 51.11 | 81.54 |
| URL group and rank first | 269.85 | 167.63 | 125.14 |
| Title group and rank first | 356.45 | 161.32 | 139.45 |

[Row-group medians](groups.md) · [File medians, volume then bind mount](tables.md) · [All group checks](decode-full.csv) · [Profiles](profile.md)

1. **File access changed the codec result.** With file scheduling, dense
   uncompressed URL counts took 157.50 ms through the Mac bind mount and
   23.66 ms on the Linux volume. Snappy took 73.36 and 58.99 ms. The key
   chunks shrank from 368 to 117 MB. Cache state, Docker file sharing
   and timing noise are part of these end-to-end numbers. For example,
   DuckDB's dense uncompressed URL count on the volume ranged from
   110 to 397 ms in that session. Avoid treating any single ratio as a
   storage recommendation.
2. **Sparse counts still pay for decompression.** Snappy accounted for
   82% of dense URL count worker samples and 88% for Title. Sparse
   counts saw 80% and 86%. Each page still contains qualifying rows.
   With grouping, Snappy fell to 24% and 32% for dense URL and Title
   while lookup and equality took 29% and 27%. For sparse grouping
   decompression was back up to 59% and 71%.
3. **The number of keys changes the bottleneck.** Dense synthetic inputs
   have the same row count, 12-byte key length and gate. On compressed
   data, grouping 1,024 keys took 18.53 ms vs DuckDB's 28.53 ms.
   At 499,604 observed keys it took 174.11 ms vs 73.27 ms. Lookup and
   equality consumed 53% of worker samples, against 5% for Snappy.
   Hashing, reserving, copying, publishing and counter updates are
   separate categories. Test changes to probe locality on this case
   alongside the broad URL and Title workloads.

## Snappy experiment

The [experimental reader](../../../experiments/snappy-copy.hex) uses
conditional selects for the common one- and two-byte offset forms. With
two bytes available it reads both bytes and chooses the distance and length
before entering the existing validation path. The tail retains the original
checks. Four-byte offsets take the original path. The release retains the
previous decoder.

[Paired tables](experiment.md) cover [file counts](copy.csv), [row-group
counts](copy-groups.csv), [Q37 and Q38](copy-reports.csv), [ranked
projections](ranked.csv), [holdouts](holdouts.csv), [volume holdouts](holdouts-volume.csv)
and two [taxi](taxi-repeat.csv) [repeats](taxi-third.csv), in that order.
Title counts improved 1.17–1.27× on the four-file cases and 1.32× on the
eight-file Linux-volume projection. Q37 and Q38 were close to even at
1.04× and 0.99×. The 41-million-row taxi projection favored the old
path in 14 of 21 bind-mount pairs, a 6.8% median latency penalty for the
candidate. The volume run slightly favored the candidate at 1.03×.
That is insufficient evidence to replace the shared decoder globally.
[Command fixtures](../../../tests/snappy_commands.py) cover all legal
copy lengths, selected distances including overlapping matches, final
one-byte offsets and 12 invalid streams. Both readers passed these cases.

## Reproduction

Run `bash benchmarks/writers_decode.sh` at the project root. The
[driver](../../writers_decode.sh) expects the local packer, Python
environment, ARM64 image, Linux DuckDB 2.0.1 CLI, original ClickBench
shards, eight projected Snappy shards, narrow taxi and region projections
and the balanced SF10 inputs. It writes a fresh directory under .build.
Each timing run alternates a new reader process and a resident DuckDB
session with eight threads. The experiment rotates a third executable.
The first round warms the inputs. All seven subsequent rounds count,
including outliers. The [volume](volume.csv) and [bind mount](times.csv)
use the same files. Staging is outside the timer.

[Input generation](../../decode_data.py) keeps the integer gate uncompressed,
uses PLAIN strings and 125,000-row groups, and checks equal values,
byte-identical gate chunks and matching uncompressed page payload lengths.
Headers can differ in encoded size. [Chunk sizes](inputs.csv) include
headers. For ClickBench the gate is IsRefresh equal to zero or one,
excluding empty keys. The synthetic gates are below 90 or 10. All 16
codec and selection combinations were also checked without LIMIT, on both
schedules, by sorting and comparing every key and count against DuckDB.

The [sampler](../../sampler-v31.hex) requests SIGPROF every 500 microseconds
of worker CPU time. Each of six runs per case must match the corresponding
uninstrumented result. The [report](../../filtered_report.py) checks the
hook and body against the packed reader. PC shares exclude blocked time
and parent ranking. A sample on a branch target cannot prove a branch
misprediction. The [raw samples](profile.csv) are separate from timing.
