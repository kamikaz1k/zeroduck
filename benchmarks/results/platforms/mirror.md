# One Linux volume for the local HTTPS mirror

31 December 2026 · [Reproduce](../../platforms/README.md#reproduce-the-storage-comparison) · [Earlier S18 study](rounds.md) · [Compute priorities](../../../TPCH-PB-PLAN.md#compute-priorities)

**The same files, snapshot, tasks, network work and answers survived the
storage change.** Only the HTTPS service sees the dataset during a read.
A coordinator and four existing workers each have one CPU and 256 MiB.
Each engine uses the same network, SQL spill and exchange limits. The
mirror has two CPUs and 512 MiB. The six containers share one ARM64 Mac.

## Matched read

Count distinct cell IDs for feature 7 in 4,097 physical two-row Parquet
files. Both engines returned 4,097. The coordinator requested 268 index
pages. Workers made 4,097 data GETs over 1,025 tasks. **Every query
fetched 1,526,728 object bytes and uploaded zero objects.** No index
publication or recovery checkpoint ran during a query.

| Same published snapshot | ZeroDuck | DuckDB 2.0.1 | Linux interface TX, ZeroDuck / DuckDB |
|---|---:|---:|---:|
| [Read-only Mac mount](mirror-bind.json.gz) | 7.244 s | 15.002 s | 20.48 / 20.59 MB |
| [Read-only Linux volume](mirror-volume.json.gz) | 5.406 s | 13.262 s | 20.50 / 20.47 MB |
| [Mac mount, repeat](mirror-bind-repeat.json.gz) | 6.836 s | 18.113 s | 20.47 / 20.69 MB |
| [Linux volume, repeat](mirror-volume-repeat.json.gz) | 5.624 s | 14.156 s | 20.49 / 20.50 MB |

The volume reduced elapsed time by 25% and 18% for ZeroDuck and
12% and 22% for DuckDB. The first Linux trial ran ZeroDuck first,
the Mac control ran DuckDB first, and the repeats reversed both engine
orders. The volume ran before the Mac mount in both rounds. The host
reported intermittent memory pressure, especially in the second Mac
trial. These two samples per engine and location cannot establish a
general speedup or cloud latency. The [offline audit](../../platforms/mirror_trials.py)
also checks each against the [original S18 settings and selected ranges](rounds-interfaces.json.gz).
Interface TX adds bytes sent by all six containers, including the private
HTTPS and worker traffic. Never add RX to this number.

### Mac file notifications

The Mac had a watcher delay before this change. With the Docker lab
idle, two earlier Mac-only tests saw all 24 filenames arrive in bursts
16–59 seconds after creation. The kernel directory signal arrived in
under 3 ms. The probe requests 50 ms latency from FSEvents.

For the [follow-up measurements](mirror-mac.json), a small probe
wrote one six-byte file in each of two
private Mac directories about every three seconds. It measured time
to the first native FSEvents callback for each filename. Each sample
belongs to the phase when its file was created. Idle means the lab
containers were stopped. Other Mac activity continued.

| Selected window | Delivered / created | Median delay of delivered names |
|---|---:|---:|
| Initial idle, 36 seconds | 22 / 24 | 19.2 s |
| Generating and loading 40,970 Parquet files in Linux | 14 / 14 | 18.6 s |
| Linux volume, both active query windows | 12 / 12 | 9.3 s |
| Mac mount, both active query windows | 18 / 18 | 21.5 s |

The idle sample missed the first two names. During that window the
Docker disk image's modification time and allocated blocks stayed
constant. The event service used about 92% of one CPU and the Mac
reported warning pressure on 11 of 12 samples. During the query
windows, warnings occurred on zero of six Linux samples and eight
of nine Mac-mount samples. Waits between queries are excluded. One
notification took 58 seconds during a pause.

Neither trial reported changes in the watched Mac dataset directory.
Image packaging still creates temporary Mac files and the Docker VM
still writes to its disk image. The new generator avoids creating
40,970 Mac Parquet paths for this fixture. Existing immutable files
can be read from either location. Both paths ran against a busy host.
Across all phases FSEvents delivered 196 of 208 names in the first
capture and 84 of 122 in the second by the end of each 100-second
observation tail. All 330 kernel signals arrived. The first capture
included Linux setup and reads, then the interrupted Mac attempt.
The second included the completed Mac repeat. Several callbacks
arrived together. These observations cannot establish the cause of
the Mac delay or a speedup for other applications.

## What gets written

- **Existing input.** The offline loader reads the chosen index roots
  and stages the referenced files once. A cold setup probe wrote
  3,296,292 payload bytes in 4,367 objects in 2.79 s. The measured
  warm deployment verified those objects in 0.97 s and wrote zero new
  payload bytes. Setup times exclude image build and worker startup.
  Original Mac files remain in place. Identical content shares a Linux
  file, even when another snapshot needs a different name. The repeat
  reused 4,097 Parquet objects from the generated 40,970-file dataset.
  It added just 270 index objects, 534,918 bytes, in 1.55 s before SQL.
- **Generated input.** The [separate generation trial](mirror-generated.json.gz)
  wrote 4,097 Parquet files and 70 index pages, 3,227,161 bytes,
  in 2.22 s directly from memory to Linux. The ordered file digest
  matched the [independent all-file DuckDB check](rounds-files.json).
  Both engines returned 4,097. This generator uses a different tree
  from the Iceberg publisher. It fetched 1,473,645 bytes in 4,167
  GETs per query, so its timings stay out of the placement comparison.
  A separate in-memory check matched all 4,097 span hashes and file
  identities. It checked the common posting, ten rare keys and six
  absent keys including both signed 32-bit extremes.
- **During queries.** Only the mirror mounts the dataset, read-only.
  Neither the workers nor the coordinator mount a Mac data directory.
  Private spill files remain separate. A disk reservation is a safety
  allowance. Payload bytes exclude allocation rounding, directories and
  the loader's local bookkeeping. No experiment contacted R2 or AWS.
- **Afterward.** Stopping this lab checks the volume name, driver and
  two ownership labels before removal. It preserves host data, the
  Apple guest and other Docker volumes. The VM can reuse freed blocks
  before its sparse disk image shrinks on the Mac.

## Why setup needs a separate limit

One process with a 128 MiB Linux memory limit ran out of memory after
179 seconds during the first large import. Docker recorded an OOM and
exit 137. At inspection, the private volume contained 295,114 complete
content objects and one partial file. A separate read-only walk of the
volume used about 5 MB of anonymous memory and 254 MB of reclaimable
kernel slab memory. That sample is from the inspection process. The
exact breakdown at the failed allocation is unknown.

The [loader](../../platforms/mirror_store.py) still has one CPU and
128 MiB. It handles up to 128 objects per message and 16,384 references
per process. Each process acknowledges its totals and exits before the
next starts. Staging stops on an invalid digest, incomplete message or
missing acknowledgement. The next setup discards an unfinished upload,
checks each cached object again and adds any missing names. The lab
continues to charge a failed batch against its 12 GiB allowance. This
protocol serves a disposable local fixture. Production snapshot
publication and query crash recovery have separate protocols.

The [intermediate run](mirror-stage-middle.json) verified 40,970 files
across three sessions. It needed just 16 new index pages. The
[recovery run](mirror-stage-recovered.json) verified all 409,700 files
and 6,557 index pages. It reused 295,108 objects and wrote 95,558,882
payload bytes in 121,149 objects. Some of the earlier pages belong only
to the smaller snapshot. Each run includes both generation and transfer.
Linux may retain filesystem caches in the VM after a loader exits. Its
memory cap applies to one process group at a time.

The [empty volume](mirror-stage-cold.json) and the recovered volume
produced the same ordered Parquet manifest and the same index root.
No SQL scan was timed on the 409,700-file input in this test.

| Local setup | Sequential loaders | New objects | New file payload | Peak loader memory | Elapsed |
|---|---:|---:|---:|---:|---:|
| [40,970 files without reuse](mirror-stage-new.json) | 3 | 41,631 | 32,259,263 B | 128.0 MiB | 21.35 s |
| 40,970 files after interruption | 3 | 16 | 245,106 B | 95.5 MiB | 10.29 s |
| 409,700 files after reuse | 26 | 121,149 | 95,558,882 B | 113.5 MiB | 159.09 s |
| 409,700 files from empty | 26 | 416,257 | 322,584,147 B | 113.6 MiB | 436.32 s |

The last two elapsed times include around 23 s and 238 s of explicit
pauses respectively. The setup timer starts after the initial guard.
The separate wait counter includes its one-second check. All three
timings exclude image builds and the earlier failed attempt.

The two 40,970-file imports also matched on the manifest and index
root. The run with all new objects reached the **128 MiB** memory
ceiling and completed. Its memory accounting includes file cache.
The peak from the largest run alone would overstate available headroom.
Any missing loader acknowledgement still stops the query before startup.

**Disk use depends on the file count.** From empty, 322,584,147 bytes
of Parquet and index payload occupied 1,733,668,864 bytes of Linux
file blocks, about 5.4×. This sums allocated file blocks once per
new content object. Directory entries, journaling and host physical
writes are outside this figure. The setup guard charged a conservative
3,438,657,536 bytes. That allowance leaves room for filesystem overhead.

## Validation

The [disk regression](spill-mirror-smoke.json.gz) ran five cases on
both engines using a read-only volume and five separate private Linux
scratch disks. All ten answers matched the [original reference](spill.md).
This includes 1,048,578 sorted rows and a ranked join. Setup reused
all seven input objects. A normal distinct count and a retry with the
partial result still available both required 7 GETs and 4,206,654 bytes.
Discarding the worker's state deliberately caused replay in each engine,
raising the cost to 13 GETs and 7,361,916 bytes. Neither uploaded objects.
Earlier checks stopped under Mac pressure before the first query and after
three answers. The completed repeat checked pressure before each query
without an extra ten-second cooldown. These checks cover local behavior.

A host preflight paused setup. An early volume run stopped after
ZeroDuck and an early Mac run stopped after DuckDB due to the host
guard. Another Mac repeat stopped before SQL. Only complete
pairs passed the audit. The new workspace check tests interrupted
transfers, corrupt content, pressure on disk and inode capacity,
foreign volume ownership and edited or incomplete receipts.

```sh
python3 -B workspace/check.py mirror-storage
.venv/bin/python -B workspace/check.py mirror-generation
```
