# How quickly can two readers trust a new index?

[Five goals](../../../CENSUS-PLAN.md#next-goals) · [Protocol](../../../INDEX-PROTOCOL.md) · [Reproduction guide](../../census/STUDY.md) · [Offline checker](../../census/protocol_audit.py)

[Checked evidence from 67 inputs](protocol-checks.json) · [Review findings](#what-changed-after-review) · [Largest local index](#what-fits-at-781-million-files) · [R2 read and update costs](#do-independent-headers-save-traffic)

**The largest network saving came from doing the work once, as files closed.**
On a fresh 3.60 GB compaction the writer had already seen every dictionary.
After commit the independent publisher needed only seven GETs and one PUT.
Two warm readers used the new index after 1.997 s. Producing, checking,
uploading and committing the files took 526.497 s. These times answer
different questions. In the [30 repeated commits](live-stage-trials.json)
both readers met the three-second lookup target 29 times. All 30 were
correct. The additional SQL checks were done within three seconds on 26.

The benchmark uses real Iceberg v2 metadata, immutable Parquet files and
private Cloudflare R2. A publisher and two separate Linux ARM64 reader VMs
share a host and one network link. Reader caches are independent. Catalog
and network calls run in host processes. The writer is explicitly notified
of a commit by the test. This is a research adapter for one table. It
neither subscribes to arbitrary cloud catalogs nor ships in the CLI.

**Final checks.** All 214 tests in the [29 local suites](../../census/STUDY.md#guest-and-independent-checks)
passed without skips, including 28 tests of the offline audit and dashboard.
All eight verification scripts reproduced the saved results byte for byte.
The [offline checks](../../census/STUDY.md#offline-checks) use the archived
measurements. They do not require access to private data or R2.

## 1. Correct publication

A writer can build a candidate before commit. Only the catalog establishes
which version won. The publisher checks both added and retired file identities,
publishes the directory last and reopens it before acknowledging success.
Readers skip a group only with verified coverage. They include every new
or unverified group when using an older directory, remove retired locations
and keep their old version pinned until release.

- [Four real versions](live-pilot.json) passed 24 reader checks and 84
  SQL executions. A previously absent value arrived, the writer missed
  a notification, an old event arrived late, and the writer restarted on
  each side of publication. Old pins still worked. The tests include an
  empty reader cache and a reader with the publisher offline.
- The [independent full decode](creation-audit.json) covered 1,781,883,877
  rows in 107 files. All 76,180,216 key and group combinations agreed. A
  valid but unused dictionary key could cause an extra read on another file.
  A missing true match is always an error.
- [Bounded change histories](lineage.json) compared 262,144 decisions against
  independent inventories. Overlapping additions and removals count towards
  the history budget even when they cancel out. [Publication exploration](publication.json)
  checked 1,990 transitions across 89 reachable states, including lost replies.
- [Thirteen writer](index_creation.json) and [ten reader](index_protocol.json)
  instruction contracts passed 61 proof conditions. The [publication](index_publication.json),
  [catalog acknowledgement](index_catalog.json), [history](index_lineage.json),
  [manifest](index_manifests.json), [region](index_regions.json) and
  [word conversion](index_membership.json) models are separate abstract
  checks. Both solvers found counterexamples for deliberately incorrect
  rules. These checks assume trusted validation, immutable identities and
  atomic conditional writes. There is no end-to-end proof.
- [The split-directory tests](../../census/test_lists.py) cover missing
  bytes, swapped pieces, interrupted uploads, an entire region disappearing
  and reappearing, and mandatory scans between indexed groups. All 288
  mask checks across 16 versions passed. In a one-byte boundary test the
  flat header could no longer publish, the split version published, and
  only the cheaper search fit. Old pins and partial failures were checked
  independently of the large-table measurements.
- The [executable round trip](slot-roundtrip.json) exercised every bit
  position. Removing 52 of 256 groups and rebuilding the surviving postings
  preserved all expected matches. A wrong offset changed 448 decisions.
- In the [three-version race](../../census/test_snapshot_race.py), two
  queries for different versions shared a deliberately stalled file HEAD.
  A compaction replaced the old files while both queries were paused. A
  third query completed on the new file first. Releasing the HEAD gave the
  original two readers the correct distinct sums of 30 and 80. Full scans
  checked all three versions in the local test store.

### When two compactors write the same rows

Two writers closed a file and built a valid draft from the same parent.
One reversed the rows. Both drafts described the same logical values, but
a lookup for 7 needed group 1 in one file and group 4 in the other. The
writers tried to move the catalog pointer at the same time. After the
store accepted one write and rejected the other, the test hid **both**
replies and gave the publisher the losing draft.

| Store | Committed group for 7 | Losing group | Files rebuilt | Dictionary GETs | SQL comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Local binding](compactors-local.json) | 4 | 1 | 1 | 4 | 12/12 |
| [Private R2](compactors-r2.json) | 1 | 4 | 1 | 4 | 12/12 |

The catalog resolved the winner. Neither the proposed sequence number
nor a genuine digest was sufficient. Before publication, the reader
included all four new groups. After publication it read only the matching
group, or none for an absent key. Both scans, both shared-index paths
and native ZeroDuck agreed for two hits and a miss while waiting, after
publication, on the previous snapshot and on a warm repeat. The losing
snapshot never acquired a public root. The R2 exercise used 221 GETs,
46 HEADs and 43 PUT attempts including setup, negative probes and
validation. The lost replies are injected after the real writes.

In the [normal reply control](../../census/test_compactors.py) PyIceberg
can reconsider a **definite** conflict. The store rejected the losing
conditional write. The retry found that the winner had already retired
both inputs. We require that exact validation failure or a direct conflict,
check one conditional attempt per writer and independently inspect the
winning snapshot. Automatic cleanup cannot delete anything through the
study adapter, so a losing draft can consume storage. A missing reply
requires a separate decision.

### When a writer cannot tell if it committed

We found a separate problem **inside** the retry loop. A successful catalog
write could lose its reply. Repeating it with the old version would fail
and report a conflict, even if the first write succeeded. An application
that then repeated the append could count the same input twice. The
earlier race suppressed replies only *after* that loop.

The [single-table client](../../census/ice_catalog.py) now attempts the
conditional pointer update once. It can confirm a lost reply by reading
back the unique metadata location. A different pointer leaves the result
**unknown**. Reconcile with authoritative history before taking any
further action. A direct conflict on the only attempt remains a rejection.
A successful reply needs no additional read.

[Thirty-four simulated combinations](../../census/test_catalog_ack.py)
exercise creation, update, errors and recovery. In a separate
[ordering model](../../../verification/index_catalog.py), Z3 and
Bitwuzla checked four safety properties, six reachable outcomes and six
deliberately unsound alternatives. The model assumes atomic conditional
writes, fresh reads and unique immutable metadata locations. It covers
one rival and one diagnostic read. It cannot guarantee those assumptions
for a storage service.

We tested these outcomes on the [local binding](catalog-local.json)
and [private R2](catalog-r2.json). Each run began with one file and
uploaded five more. Four joined the table. The uncommitted file contained
an extra value of 10,000 for both keys, which would expose accidental use.

| What actually happened | Hidden reply | What the client saw on reread | Safe result |
| --- | --- | --- | --- |
| A committed alone | Accepted | A | Confirmed |
| A committed and B appended on top | Accepted | B | Unknown, A's rows present |
| B beat A to the same parent | Conflict | B | Unknown, A's rows absent |

Each case sent one conditional write and one diagnostic GET. The harness
hid the reply by injecting a timeout inside the transport after storage
answered. Neither contested case caused another append. The test then
pinned the actual history and recovered across four changes. SQL checks
covered a key present since the first version and one first seen on the
fourth. At version five they returned count/sum of 4/82 and 2/14.
Both stores passed **14/14 comparisons**, each with both scans, both
shared paths and native ZeroDuck. This includes reading the first version
again. The R2 run used 573 GETs, 136 HEADs and 44 PUT attempts including
setup and validation. Faults are deliberate, with no transport retry.
The study does not automatically resolve every ambiguous write for an
application.

### Checks along the shortcut

[Tests of catalog hints and root types](../../census/test_publication.py)
injected 24 contradictions into otherwise valid inputs. Before the guard,
exact-root admission accepted all of them. The new reader rejects them.
The cases include a changed schema, delete counts and boolean or decimal
values masquerading as integers. There is no extra manifest read.
[Transport checks](../../census/test_transport.py) reject a valid whole
object returned for a smaller requested range, mismatched versions,
malformed write replies and incomplete local writes. These cases use
injected responses. The original private R2 measurements saw no such
error.

### What changed after review

| Concern | Before | With the current checks |
| --- | --- | --- |
| Ninth all-partition append | A rare key and a missing key each opened 32 partitions | Refresh from verified index pages. One and zero partitions respectively through 12 appends, also at 512 partitions |
| Many tiny updates | 17 cold requests at append eight | Refold a bounded tail. Five requests at append eight on the 32-way fixture. Peak seven over 12 appends. Peak 52 on the 512-way fixture |
| Shared cache blocked unrelated reads | 609 ms while another lookup waited on two simulated 300 ms reads | 0.843 ms on the same 32-way test. Network I/O runs outside the cache lock |
| A plain or mixed group blocked publication | A dictionary-only path had no supported key list | Keep an explicit scan entry for the unverified group. Valid groups remain indexed. Damaged files and unsupported schemas still fail visibly |

The [original](creation-before.json), [32-way](creation-after.json) and
[512-way](creation-512.json) runs are local. The [mixed-file tests](../../census/test_creation.py)
also check SQL answers. These bounds describe the workload tested. Large
vocabularies and mandatory scan groups can still increase lookup cost.

## 2. Stage during compaction

[One fresh remote job](live-stage-large.json) rewrote 81 files into 45
files with 1,439 groups and 1,347,714,137 rows. It verified every row.
The 14.42 s of dictionary capture overlapped production. The new publisher
read 79,329 bytes, including the catalog, manifests, draft and root. The
[earlier independent path](PARTITIONS.md#update-lag-and-missed-notifications)
needed 1,439 dictionary GETs and 89,962,251 dictionary bytes after commit.
The producer still writes index objects. Moving this cost earlier does not
make it disappear.

| Clock from commit | Fresh R2 run |
| --- | ---: |
| Root verified by publisher | 1.310 s |
| Both warm readers confirmed the new selection | 1.997 s |
| Both readers also finished the subsequent SQL checks | 3.203 s |

The follow-up clock starts at the Iceberg pointer acknowledgement and stops
when the slower reader has verified the expected selection. Each timed job
re-encodes and verifies all rows locally. It checks the existing R2 outputs
by hash and size before reusing them. Every job creates new committed
Iceberg metadata and a new verified index root. Separate reset commits
restore the original input inventory. There is only one fresh 3.60 GB upload.

### The original 30 commits

[Raw timings and operations](live-stage-trials.json). Median and nearest-rank
p95 are computed independently for each interval. Intervals overlap so
their percentiles cannot simply be added.

| Stage | Median | p95 | Slowest |
| --- | ---: | ---: | ---: |
| Producer to commit, including row comparison | 187.109 s | 363.998 s | 367.212 s |
| Capture within that interval | 16.174 s | 24.263 s | 28.052 s |
| Prepare the draft, also before commit | 3.223 s | 8.227 s | 13.809 s |
| Commit to verified publication | 1.075 s | 1.577 s | 2.479 s |
| Publication through both lookups | 0.642 s | 1.293 s | 1.305 s |
| **Commit through both lookups** | **1.755 s** | **2.870 s** | **3.784 s** |
| Commit through both subsequent SQL checks | 2.540 s | 4.459 s | 5.162 s |

**29 of 30 passed the freshness target.** Trial 18 combined the slowest
publication and slowest subsequent reader interval. Every reader confirmed
the expected group and each warm SQL comparison spent zero additional
index requests. No version was dropped or counted as fast after an error.
The series contains just one timing miss, which limits what it can tell
us about rare stalls. Both readers shared a machine and network link.

| Role across all 30 | GET | HEAD | PUT attempts | MB received | MB sent |
| --- | ---: | ---: | ---: | ---: | ---: |
| Producer and metadata | 2,592 | 1,350 | 150 | 71.43 | 2.98 |
| Stage postings and drafts | 30 | 60 | 120 | 1.37 | 61.61 |
| Publisher | 210 | 0 | 30 | 3.53 | 0.27 |
| Two readers through lookup | 360 | 0 | 0 | 3.98 | 0 |

Each handoff cost 19 reads and one write, including both readers.
At the study weights of $0.36 per million reads and $4.50 per million
writes, those 30 handoffs cost about **$0.00034** in operations. Counting
the first two rows as well gives about $0.00301. These are adapter
attempts at fixed rates, before allowances and storage. They exclude
setup, input resets, controls, validation queries and new Parquet
uploads. The 60 conditional posting PUTs for existing content returned
conflicts. Each required a subsequent HEAD to confirm the same digest and
size. They appear under `failed` in the raw staging counters. There were
zero transport retries in these four rows.

The repeated experiment also has its own network cost. We counted the
following work **outside** the producer and handoff figures above. The
resets restore the same starting inputs ahead of all 30 jobs and five
controls. They are an artifact of this test.

| Additional step | GET + HEAD | PUT attempts | Payload both ways |
| --- | ---: | ---: | ---: |
| 35 resets | 7,945 | 210 | 221.51 MB |
| Five producer controls | 363 | 25 | 3.82 MB |
| SQL validation on both readers | 240 | 0 | 155.00 MB |

These three categories add about $0.00413 in operations. Setup, warming
the readers, restoring control checkpoints and storage are separate.
The counts come from recorded calls, not a provider invoice.

### Can the readers get ready in parallel?

The original publisher loads the committed table, checks the draft and
writes the new root. Then the two readers load the committed table.
In the [parallel comparison](overlap-r2.json) readers can fetch the catalog
and table metadata early. The publisher also downloads the draft while
checking the commit. No reader uses a draft as authority. Publication,
root validation and both verified lookups stay on the timed path.

| Commit through both lookups | Trials | p50 | p95 and worst | Within 3 s | Operations per commit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Serial discovery | 12 | 1.684 s | 1.949 s | 12 | 19 reads + 1 write |
| Parallel discovery | 12 | 1.290 s | 2.149 s | 12 | 19 reads + 1 write |

We alternated the order in six blocks of four commits. Parallel won
**9 of 12 adjacent pairs**, with **22.4% median paired time saved**.
Dropping one pair at a time gives 18.9–25.9%. The slowest parallel result
cost 0.20 s more than the slowest serial result. With 12 trials per mode,
the reported 95th percentile is the maximum. Both paths kept the same
traffic and coverage, so the next producer trial uses parallel discovery.

This separate experiment reused the same 45 closed files. It measured
neither encoding time nor a fresh upload. All 24 handoffs used zero
dictionary GETs and all SQL checks passed. The last of the two SQL results
arrived within three seconds 22 times. The 24 handoffs used 456 GETs and
24 PUTs, about $0.00027 at the study rates with zero retries. Keep this
cohort separate from the original 30. The last producer needed 273 metadata
GETs even though the publisher's metadata request count was unchanged.

### Producer time

The first five alternating pairs put median producer overhead at **+5.08%**
against a target below 5%. Individual effects ranged from −31.26% to +58.84%.
Dropping any one pair moves the median into a range from −11.05% to
+16.29%. We therefore cannot tell from these five pairs alone if staging
costs more than the target. One additional [name computation](producer-digest.json)
over the closed bytes consumed 2.02 s of thread CPU. Sharing the computed
name preserves independent content verification. It can save only a small
fraction of a several-minute rewrite. We measure its effect separately.

| Original pair | Without staging | With staging | Change |
| ---: | ---: | ---: | ---: |
| 1 | 156.02 s | 198.92 s | +27.50% |
| 2 | 229.15 s | 364.00 s | +58.84% |
| 3 | 248.31 s | 180.82 s | −27.18% |
| 4 | 165.79 s | 174.22 s | +5.08% |
| 5 | 156.15 s | 107.34 s | −31.26% |

One early warning for sustained use was the cost of committing metadata.
The first timed rewrite at sequence 6 needed 13 producer metadata GETs.
At sequence 72 this rose to 145, even though the data was the same size.
The publisher needed four metadata GETs throughout, but the associated
bytes rose from 64,657 to 127,525. This was a controlled workload with
many resets. The [manifest comparison](../../census/manifest_study.py)
tests whether carrying old retirement records forward explains the growth.

### Producer follow-up on the same files

The upload and index tasks now share the computation of a file's name.
Each still independently checks the file bytes. This avoids one digest
pass. Six new pairs alternated which job ran first. Timing starts with
the input and ends at the catalog acknowledgement in both arms. The
revised publication order applies only after that acknowledgement.

[Six additional pairs](producer-recheck.json) gave **+5.15%** by the
paired median. This misses the strict <5% goal, just like the original
+5.08%. Omitting one of the six pairs in turn gives a range of −0.70%
to +10.99%. Three pairs were faster with staging and three slower. There
is no reliable basis here to rank the two implementations on total time.

| Pair | Off, s | On, s | Wall change | Encode and check Δ s | Producer CPU Δ s | Both ready, s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 159.26 | 158.15 | −0.70% | −6.62 | +4.01 | 1.104 |
| 2 | 173.72 | 150.20 | −13.54% | −25.54 | −5.88 | 1.002 |
| 3 | 216.27 | 240.04 | +10.99% | +14.03 | +12.12 | 1.649 |
| 4 | 121.72 | 162.23 | +33.28% | +30.42 | +16.62 | 1.116 |
| 5 | 131.36 | 157.67 | +20.03% | +14.35 | +12.39 | 1.193 |
| 6 | 144.24 | 134.77 | −6.57% | −9.66 | −0.33 | 1.373 |

The background task spent a median **12.44 s** extracting and checking
the keys. The foreground waited only **0.17 s** for it. Preparing a
digest-bound draft took another **2.33 s**. Together, the measured wait
and draft were 1.63% of the matched control time by paired median.
This excludes indirect competition for resources. Encoding and checking
alone varied by −25.54 to +30.42 s within pairs. CPU time measures just
the host producer process, excluding the guest, bridge and other programs.
Median producer CPU change was +6.89%. Naming took 1.73 s of thread CPU
in controls and 1.77 s with staging. Both versions keep the independent
file verification.

All six staged commits reached both warm readers within three seconds.
Median visibility was **1.154 s** and the worst was **1.649 s**. SQL
also finished within three seconds in all six cases, with median 1.890 s
and maximum 2.289 s. Keep this sample separate from the first 30 commits
and the publication comparison.

The publisher and two readers made **114 GETs and six PUTs** for 3.13 MB
of responses, with zero dictionary GETs, about $0.000068 in operations.
The six staged producers had another 1,800 GETs, 270 HEADs and 30 PUTs.
Preparing the index used six GETs, 12 HEADs and 24 PUT attempts. Twelve
of those PUTs found identical content already present and each required
a HEAD check. Counting the producers, draft preparation, publication and
reader discovery gives $0.00106 at the study rates. Controls, resets and
SQL validation add $0.00508. The resets alone cost 10,716 GETs. The
last producer control at version 160 used 321 metadata GETs for 9.13 MB.

### Why old rewrites kept costing the producer

On two isolated Iceberg tables, each commit rotates the same 64 rows into
a new file and keeps one other file. In one table, PyIceberg 0.12 carries
the records of earlier file removals into each new list of manifests.
In the second, the writer leaves those references in the snapshots that
need them. Both retain the removals from the current commit. This changes
the *new list*, without deleting any object or rewriting an older version.
The [protocol](../../../INDEX-PROTOCOL.md#keeping-old-commits-readable-without-carrying-every-old-manifest)
describes the exact eligibility checks.

| Private R2, 12 alternating pairs | Original | Shorter list |
| --- | ---: | ---: |
| Metadata GETs on first → last rewrite | 5 → 29 | 5 → 9 |
| Metadata GETs across 12 rewrites | 214 | 104 |
| Metadata bytes received | 912,489 | 422,213 |
| Commit GETs / PUTs including catalog | 226 / 61 | 116 / 61 |
| Estimated operation cost for 12 commits | $0.000356 | $0.000316 |
| Median time to commit | 1.610 s | 1.250 s |
| Publisher GETs to follow 12 changes | 37 | 37 |

[Private R2](manifest-r2.json) · [Local control](manifest-local.json) ·
[Local SQL repeat](manifest-sql-local.json). The shorter list was faster
in 11 of 12 remote pairs, with a 23.15% median paired saving. Each clock
starts after preparing the identical small Parquet output and ends at the
catalog acknowledgement. The separate setup, publisher and validation
traffic is recorded in the sources. These clocks isolate a growing cost in
the producer. Applying one change already avoids the older history.
This experiment gives no estimate of the percentage saved encoding or
uploading gigabytes of new data.

**How a correct sum could have fooled us.** Each layout passed inventory
checks for all 13 versions and all 12 paths from an older version to the
newest. The six hits for key 7 always sum to 491. Inside the replaced file,
the matching groups moved from 1, 3, 4, 6, 8 to 1, 3, 5, 6, 8, counting
from one. We checked the exact files and group positions. While behind,
readers included all eight replacement groups, even for an absent key.
A fresh lookup, a repeat and an independent build with 64 partitions all
selected the new positions. The old reader still selected the old ones.
All 20 remote cases agreed across both SQL scans, both engines with the
shared index and the native ZeroDuck path. The SQL tests run after the
commit comparisons.

## 3. Query through SQL

Both engines run scans and indexed queries on the same projected data.
The shared control uses one transfer per pair of engines. The fifth path
gives ZeroLang the original SQL and separately plans and fetches the selected
ranges. The host still handles Iceberg, metadata and range transport.
[What is native](../../../INDEX-PROTOCOL.md#who-makes-the-sql-decision) explains
the split. This comparison uses DuckDB 2.0.1 in the test guest. A shared
index speedup over a scan benefits either engine.

### Prepared reads on a small table

Median wall time in milliseconds over 12 repeats after admission. Each row
uses the same predicate for all five paths. An absent key can return a
verified empty aggregate. Broad searches read all three groups.

| Predicate | DuckDB scan | ZeroDuck scan | DuckDB shared | ZeroDuck shared | ZeroDuck native |
| --- | ---: | ---: | ---: | ---: | ---: |
| Newly added hit | 126.9 | 123.6 | 93.8 | 98.4 | 86.4 |
| Retained hit | 175.8 | 169.0 | 121.0 | 122.4 | 121.3 |
| Absent | 131.6 | 122.1 | <0.1 | <0.1 | 0.1 |
| Broad | 110.1 | 116.9 | 123.0 | 118.8 | 129.0 |

[Prepared study](prepared-r2.json) · [Plan every time](native-r2.json).
Reusing a plan avoids repeated header and footer transfers. With a warm
index and fresh planning, the native path took 526 ms for the new hit
versus 414 ms for shared DuckDB. A broad query gave little opportunity to
prune. Timings depend on request ordering, host load and the network.

### Prepared reads on the 3.60 GB rewrite

| Path | p50 | p95 | Data per nonempty statement |
| --- | ---: | ---: | ---: |
| ZeroDuck shared | 197.4 ms | 303.9 ms | 1 GET, 2,517,820 bytes |
| DuckDB shared | 201.8 ms | 397.3 ms | 1 GET, 2,517,820 bytes |
| ZeroDuck native | 220.3 ms | 283.9 ms | 1 GET, 2,517,820 bytes |

[Raw prepared runs](prepared-large.json). With 12 repeats, p95 here is
the maximum. Each path fetched the data again with zero warm index GETs.
The separate full scan checked both engines on 3,600,295,024 bytes in
498 data requests. We did not repeat that full transfer on every trial.
The large saving is the difference between indexed and scanned bytes.
These results give no basis for a general 2× advantage over indexed DuckDB.

The [local read gate](read-protocol.json) passed all eight timing checks and
1,296 SQL answers using default temporary-file reuse. It investigates paired
median regressions over 5% that also exceed 0.05 ms for planning or 1 ms for
SQL. A [separate diagnostic](read-no-reuse.json) disabled reuse and was
slower. These checks are independent of the network timing tables.

The [repeat after the largest build](read-final.json) also passed all
eight comparisons and 1,296 SQL answers. Paired median planning time
rose by 0.0046 and 0.0449 ms. None of the six paired SQL medians rose.
The comparisons are against each engine's own frozen path on the local
fixtures. They check for regressions on ordinary reads. They cannot
predict the latency of a cold network lookup on millions of files.

### Does a long history slow down cold starts or warm SQL?

The [read-only large-table study](inventory-r2.json) compared four pairs in
alternating order on version 160. Each load started at the catalog. The
control read every manifest. The other path skipped 158 of 160 manifests
that listed only past file removals. Both kept the current additions and
retirements. This is a full inventory for a scan or a rebuild. A reader
that already has the exact index can bypass the inventory.

| Per cold inventory | Every manifest | Skip historical removals |
| --- | ---: | ---: |
| GETs | 163 | 5 |
| Response bytes | 4,658,168 | 201,399 |
| Median time | 12.674 s | 0.379 s |
| Slowest of four | 13.407 s | 0.492 s |
| Estimated request cost per 1,000 opens | $0.05868 | $0.00180 |

All eight loads produced the same 45 files, 1,439 groups, 1,347,714,137
rows and 3,603,055,378 bytes. Outside the timing window we opened every
skipped manifest. All **9,954** entries were retirements. We compared
the full descriptors with a separate Iceberg scan plan and recomputed
the latest membership from the parent, including all 81 removals and
45 additions. These checks used 328 GETs and 9.25 MB. The [smaller local
test](inventory-local.json) also retained a file across rewrites.
The [model](index_manifests.json) and [16,000 generated
cases](../../census/test_manifests.py) include a zero-row file that is
still live, partial counts, delete manifests and current removals.
The shortcut is enabled for initial inventories. The producer experiment
that changes what goes into the next manifest list remains opt-in.

**Warm SQL has a different cost.** The [prepared test at version
160](prepared-head.json) opened the catalog pointer, table metadata and
one index root per reader in four GETs, 154,428 bytes. It never enumerated
the files. This version reused verified output files in a control commit.
It supplies a read test, without another measurement of time to publish.

| Warm hit, 12 repeats | Version 2 median | Version 160 median | Version 160 maximum |
| --- | ---: | ---: | ---: |
| ZeroDuck native | 220.3 ms | 205.8 ms | 248.4 ms |
| ZeroDuck shared | 197.4 ms | 203.4 ms | 339.8 ms |
| DuckDB shared | 201.8 ms | 210.2 ms | 360.2 ms |

All 26 cases (first use plus 12 repeats per key) matched expected counts
and sums. On repeats, key 6975 cost one data GET of 2,517,820 bytes.
The two controls used the same physical transfer. Key 22301 cost zero
data GETs. Neither case made additional index GETs. These runs were at
different times. The consistent request counts are stronger evidence than
the differences of a few milliseconds.

### Queries that arrive before publication

With a missing root the SQL guest can wait once if expected transfer savings
justify it. A notice permits exactly one check for that version. If the
index is still missing, include all uncovered groups or reject the plan
before exceeding the budget. The [R2 controls](native-r2.json) include
a timeout, a successful recheck, broad access without waiting and a scan
without an ancestor. No query can conclude absence from a timeout.

In a [small local rehearsal](early-bursts-local.json) the four bursts of
ten queries made 111, 34, 36 and 111 GETs plus HEADs. Only the middle
two shared concurrent downloads. There was no sharing of query results,
mutable catalog heads or data payloads.

### Eight bursts on private R2

[All 80 SQL statements](early-bursts-r2.json) started before publication.
Each new commit had two warm readers and five independent SQL sessions
per reader. We alternated plain and shared requests in the order ABBA
twice. Every query rechecked the new directory, selected the same single
group as the full-scan control and returned count 1 and sum 1. Both old
pins still worked after the burst. There were no refusals and no retries.
As with the timing repeats, we used verified, already closed Parquet files.

| Four bursts per mode | Ordinary | Share in-flight metadata |
| --- | ---: | ---: |
| GET + HEAD over 40 searches | 414 + 40 | 128 + 8 |
| Metadata MB per 10 searches, mean | 1.688 | 0.458 |
| Parquet MB per 10 searches | 25.178 | 25.178 |
| Median explicit wait | 321 ms | 336 ms |
| Median planning time, including wait | 1,957 ms | 1,368 ms |
| Median data fetch | 936 ms | 906 ms |
| Median SQL execution | 49 ms | 59 ms |
| Median commit to answer | 3,270 ms | 2,660 ms |
| p95 commit to answer | 5,004 ms | 3,227 ms |
| Operations per 1,000 bursts at study rates | $0.0409 | $0.0122 |

A reader can join another session's request for the exact same object,
operation, version and range. There were 320 joins and 318 fewer observed
operations. Request timing also changes cache reuse. **70% fewer requests**
translated to 4.6% fewer total response bytes because the data payload
remained independent. Median completion improved 18.6%. The two modes
saw different publisher times, and the Mac was busy. The comparison
includes only four independent bursts per mode. Treat the latency effect
as an observation, not a general speedup.

| Burst | Mode | Publish ms | GET + HEAD | Total MB | Wait p50 ms | Done p50 ms | Last ms |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Plain | 1,619 | 113 | 26.848 | 297 | 4,980 | 5,534 |
| 2 | Shared | 868 | 34 | 25.626 | 309 | 2,545 | 2,934 |
| 3 | Shared | 1,009 | 34 | 25.630 | 366 | 2,625 | 2,682 |
| 4 | Plain | 1,168 | 114 | 26.866 | 448 | 3,082 | 3,265 |
| 5 | Plain | 2,088 | 113 | 26.866 | 321 | 3,964 | 4,135 |
| 6 | Shared | 1,350 | 34 | 25.641 | 420 | 3,161 | 3,255 |
| 7 | Shared | 1,141 | 34 | 25.645 | 260 | 2,719 | 2,939 |
| 8 | Plain | 1,240 | 114 | 26.884 | 219 | 3,019 | 3,224 |

Publish and completion run from commit. The explicit wait begins after
catalog admission and checking the earlier coverage. It ran for at most
462 ms here. In a local test, a timeout at the precise fallback budget
returned the expected sum. One byte less caused an explicit refusal before
a data GET, as did a stale but checksum-valid directory.

**Network target met.** The ten actual early arrivals in every burst
read 25,178,200 bytes of Parquet. Adding **990 modeled** covered searches
at 2,517,820 bytes each gives **2.518 GB** per thousand. Immediate scans of
the same 45 unindexed files for the ten arrivals would give **38.496 GB**.
This avoided all modeled excess in this sample. The target was to avoid
90% and stay below 6.12 GB. We measured the full scan separately. We did
not download 36 GB during each burst. Any plan over 8 MiB would have
failed this test. These inputs do not establish how often a long outage
would cause a refusal.

The query projections exclude metadata and producer work. Across eight
updates the publisher issued 56 GETs and 8 PUTs, transferring 1.31 MB.
The producer used 1,312 GETs and 40 PUTs, transferring 37.96 MB. Staging
used 8 GETs, 16 HEADs and 32 PUT attempts, transferring 16.79 MB. Those
are adapter payloads, including duplicate conditional uploads, outside
the read-only component of the comparison.

## 4. Rebuild without help from the producer

Each worker runs a ZeroLang builder in the same offline VM. Each remote
run reads the same 45 files with a shared ceiling of 16 dictionary requests
in flight. Publication and probes use an in-memory store for this experiment.
The clock includes serial validation and folding, and excludes file production,
table commit and a durable root write.

| Workers | R2 median | R2 groups/s | Local median |
| ---: | ---: | ---: | ---: |
| 1 | 39.22 s | 36.7 | 5.06 s |
| 2 | 27.45 s | 52.4 | 3.64 s |
| 4 | 18.72 s | 76.9 | 4.09 s |

[Remote](worker-fixed.json) · [Local](worker-local.json).
Three rotated runs per setting. Four workers improved end-to-end remote
throughput by 2.10× over one. The worker phase alone improved 2.57×.
Two workers were fastest locally. Every worker count produced the same
membership digest. Each remote pass read 92,911,371 bytes in 1,484 GETs
and 45 HEADs before any retries.

### Does the 2× result hold under continuous load?

**No.** The [uninterrupted test](worker-continuous-r2.json) measured
**1.41×** across 8,634 groups per setting, below the 2× goal. Each block
runs three complete jobs back to back. The two comparisons measured 1.61×
and 1.24× in opposite orders.

| Block | Workers | Elapsed | Building files | Serial assembly | Groups/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 124.09 s | 117.64 s | 6.26 s | 34.79 |
| 2 | 4 | 76.91 s | 69.47 s | 7.16 s | 56.13 |
| 3 | 4 | 88.93 s | 81.68 s | 7.13 s | 48.54 |
| 4 | 1 | 110.04 s | 102.38 s | 7.56 s | 39.23 |

Use all elapsed time including the probes. One worker sustained 36.88
groups/s and four achieved 52.06. All 12 jobs matched the reference digest,
using 17,808 GETs, 540 HEADs and 1,114,936,452 bytes, no retries. The
shared Mac was busy with other work, including simulator and filesystem
activity. The study measures the observed system, with no way to isolate
the effect of host load from network conditions.

The four workers held tasks for 99.1% and 98.5% of their available time in
these blocks. That includes waiting for storage. Even eliminating all
14.29 s of serial work in the four-worker runs would only raise the ratio
against the unchanged single worker to about 1.55×.

### Does sharing the network slots help?

Each worker verifies a file and builds its index between downloads. With
four private queues, the other workers cannot borrow the slots of a busy
worker. In the shared version all four submit to **one pool of 16 slots**.
File identity checks and footer reads count against the same limit. We
rotated all six possible orders of one worker, four fixed queues and four
sharing a pool on the [same R2 objects](worker-slots-r2.json).

| Schedule | Median job | Mean requests in flight | Mean call | Total groups/s | [Local median](worker-slots-local.json) |
| --- | ---: | ---: | ---: | ---: | ---: |
| One worker | 34.64 s | 5.72 | 123.8 ms | 40.94 | 6.00 s |
| Four fixed | 17.16 s | 10.65 | 106.6 ms | 83.71 | 2.92 s |
| Four shared | 12.01 s | 13.75 | 99.5 ms | 117.18 | 2.74 s |

Sharing won **6/6** on R2. Paired time savings were 3.38%, 31.01%,
38.57%, 43.85%, 29.96% and 14.34%. The median was **30.49%**.
Combined throughput was **2.86×** one worker and **1.40×** the fixed
queues. The local rehearsal won four times with 10.22% median savings.
Each of the 18 R2 jobs performed the same 45 HEADs, 45 footer GETs and
1,439 dictionary GETs, totaling 27,522 calls and 1,672,404,678 response
bytes across the trial. No retries. About $0.00991 in operations before
setup. All output digests and hit and miss probes agreed.

**What changed.** Mean in-flight calls equal total time spent in logical
requests divided by the worker phase duration. That phase averaged 15.31 s
with fixed queues and 11.06 s with sharing. All layouts reached a peak of
16 calls. Peak alone concealed the idle slots. Calls were somewhat faster
with sharing in aggregate, though in round one they took longer. Average
serial assembly also fell from 1.86 to 1.20 s even though its code was
unchanged. The host and connection varied during this comparison.

As an optimistic estimate, replace the worker phase with total time in
calls divided by 16. Keep the rest of the job unchanged. Perfect scheduling
at unchanged request times could save at most another **12.7%** of the
shared total here. This assumes all CPU work can overlap, even though
a footer depends on its file identity and dictionary ranges depend on the
footer. The rotated runs qualify for a separate uninterrupted test.

### Did the shared queue win under continuous load?

**One win each.** We kept the fixed queues. Sharing saved 6.83% overall
against four fixed queues, above the required 5%, but we also required it
to win both comparisons. The [R2 test](worker-blocks-r2.json) rotated
blocks of three uninterrupted jobs forward and back. We also ran a
[local control](worker-blocks-local.json) that saved 29.00% with sharing.
Use the remote results to choose the R2 schedule.

| Block | Mode | Three jobs | Active calls of 16 | Mean call | Groups/s |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | One worker | 93.78 s | 5.70 | 107.9 ms | 46.03 |
| 2 | Four fixed | 42.52 s | 11.11 | 89.8 ms | 101.53 |
| 3 | Four shared | 44.85 s | 13.30 | 116.0 ms | 96.25 |
| 4 | Four shared | 37.69 s | 13.98 | 103.6 ms | 114.55 |
| 5 | Four fixed | 46.07 s | 10.56 | 95.3 ms | 93.71 |
| 6 | One worker | 98.80 s | 5.77 | 117.9 ms | 43.69 |

The first pair took **5.48% longer** with sharing. At the measured
occupancy and time outside the worker phase, the calls would have needed
to average under 109.3 ms to win. In the reverse order they needed to
average under 129.1 ms and did, saving **18.19%**. To reproduce that
calculation, subtract the shared run's time outside the worker phase
from the fixed run's duration, multiply by the shared run's average
occupancy and divide by 4,587 calls. This describes the sensitivity to
call duration. The adapter cannot distinguish storage service time from
local queuing and network delay.

Across two blocks per mode the rates were 44.83, 97.46 and 104.61 groups/s.
The four-worker schedules reached **2.17× fixed** and **2.33× shared**
relative to one worker. As in the rotating study, all 18 jobs produced
identical receipts at 1.672 GB total and 27,522 calls, no retries. The
earlier fixed schedule reached 1.41× on the same files. This is evidence
that 2× is possible and that it varies with the host and connection.
These are index-build comparisons. DuckDB SQL timings are separate.

### When arrivals outrun the workers

We offered five jobs on each schedule, independent of completion. All four
workers serve one job at a time. Two more jobs can wait. When all three
slots are full, the caller gets an explicit refusal and must retry or
reconcile from the last covered snapshot. No job can advance the catalog
watermark by joining the queue. A reader must still include uncovered data
or refuse the query when a correct scan would exceed its budget.

| Interval | [R2](worker-arrivals-r2.json) accepted | Median lag | Worst lag | [Local](worker-arrivals.json) accepted | Worst local lag |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60 s | 5/5 | 17.73 s | 20.45 s | 5/5 | 5.03 s |
| 30 s | 5/5 | 21.71 s | 30.13 s | 5/5 | 4.62 s |
| 10 s | 4/5 | 59.67 s | 74.85 s | 5/5 | 6.90 s |
| Together | 3/5 | 36.43 s | 61.32 s | 3/5 | 13.96 s |

Lag runs from scheduled arrival through verification of accepted jobs.
On R2 the fourth job at ten-second spacing spent **54.63 s waiting** and
20.22 s in service. The fifth was refused. At 30 s no job arrived to a
backlog, but the last one ran slightly over the interval. These are short
bursts with prepared files. They do not establish a sustained ingestion rate.

All 17 admitted R2 jobs matched the same independent reference. They used
25,993 requests and 1,579,493,307 bytes in total, without retries. That is
about $0.0094 in operations at the study rates. The separate reference build,
producer and durable publication are outside this measurement. The maximum
submission delay on R2 was 28.74 ms.

### Competing writers

Two separate private R2 races tested the [ordinary](worker-race.json) and
[list-enabled](worker-lists.json) layouts. A conditional write on the
ownership record seals the winner. The late writer could not seal after
takeover. A lost acknowledgement recovered the winning directory. This
election is tested separately from the single-publisher timed handoffs.
[Cleanup](../../census/test_retention.py) removes only in-memory objects.
Cloud deletion requires a durable pin registry and coordination with Iceberg.

## 5. Read across scattered partitions

This is a **synthetic index on real R2**, sized to 1,953,125 files and
7,812,500 groups. Only the index exists at this scale. It represents the
file count of 1 PB at 512 MB per file.

| Placement of 512 hits | Cold GETs | Cold index bytes | Extra GETs over 12 repeats |
| --- | ---: | ---: | ---: |
| 1 partition | 5 | 801,504 | 0 |
| 8 partitions | 33 | 2,158,195 | 0 |
| 512 partitions | 512 | 5,786,449 | 0 |

[Final embedded directory](lists-embedded.json) · [Earlier whole-directory and detached controls](lists-large.json).
The original whole-partition reader rejected the scattered plan.
The new one opened 32,693 descriptions in 512 packets of at most 64 file
slices. It reached the logical request limit exactly. A broad key still
hit a visible capacity error. A single cached selection now also avoids
a second round of downloads on the eight-partition test.

The [network comparison](lists-sweep.json) kept the reference separate.
With 512 GETs and 5.79 MB, increasing concurrency from 8 to 16 reduced the
three-run median from 8.41 s to 5.81 s. At 16 in flight, combining ranges
down to 384 GETs improved the median again to 5.04 s but cost 24.71 MB.
Retain the smaller reads by default. Three runs on one connection cannot
determine the best concurrency for other deployments.

[MovieLens](lists-movielens.json) checked a different real distribution
locally. Both engines scanned all 32,000,204 ratings and checked the
selected groups. Native ZeroDuck also agreed for 0, 1, 5, 1,080 and
102,929 matching ratings. No warm lookup needed another index GET.

### Scaling the same change

[The local experiment](../../census/scale_change.py) groups an unordered
inventory on real temporary disk and builds a packed index with the
ZeroLang guest. The file descriptions and dictionaries are synthetic.
No Parquet bytes, R2 calls or Iceberg commits are timed here. Each trial
starts at the same parent. It replaces files with new immutable names and
puts the same four groups in reverse order. A key in the first group must
move to the fourth. While coverage lags, a search for an absent key must
still include **all four groups** of every replacement. The parent must
keep selecting its original group after the new version is published.

| File descriptions | Partitions | Initial scratch | Decoded list header | Eight together, MB in / out | Eight scattered, MB in / out |
| ---: | ---: | ---: | ---: | ---: | ---: |
| [65,536](change-edge.json) | 32 | 8.52 MB | 0.14 MB | 2.52 / 0.73 | 5.54 / 5.27 |
| [1,953,125](change-large.json) | 512 | 253.91 MB | 4.30 MB | 6.29 / 3.41 | 28.13 / 11.81 |
| [3,906,250](change-double.json) | 1,024 | 507.81 MB | 8.64 MB | 10.06 / 5.59 | 30.51 / 13.98 |

The update totals include opening the old root. Eight together means
eight replacements in one partition. Scattered places one in each of
eight regions. Almost all the work for a local change is shared. At
3.91 million descriptions, replacing one file wrote 5,592,046 bytes.
Replacing eight together wrote only 723 additional bytes.

The cost follows the number of **regions touched**. One changed file
per region at 1.95 million descriptions read 165.25 MB and wrote
156.18 MB for 128 replacements. At 3.91 million it read 327.97 MB and
wrote 311.25 MB for 256. None of these changes required looking at
unchanged Parquet pages. They still required repacking index pages.

**The fixed search got more expensive.** With 512 matches on the original
versions, logical index traffic rose from 5.79 to 19.55 MB. Both used
512 reads. In the larger test, 11.84 MB was gap space pulled in to keep
the number of reads down. After replacing one file per region, the same
search at 3.91 million exceeded the request cap. Counting hits alone
would have missed that limit.

On all five versions at 3.91 million, 1,024 hits together or in eight
partitions fit. One per partition exceeded the 16 MB decoded packet
limit every time. The shared selector and native SQL planner agreed on
32 complete plans and six refusals. The guest checked SQL, snapshot
coverage, physical slots and ranges. Each matched group was assigned
a 2,517,820-byte illustrative data range. These are plans, with no
synthetic data bytes counted as transfers.

[Independent admission tests](../../census/test_native.py) ran at
7,812,500, 15,625,000 and 31,250,000 groups. They cover the exact 8 MiB
extent, 8 GiB total and 4,096 request boundaries, one byte past each
byte limit and one request too many. A valid index selection can still
lead to a refused data plan.

### How much space does the first build need?

At 130 bytes per synthetic descriptor the default 256 MiB spill holds
2,064,888 records with 16 bytes to spare. The next record is refused.
The larger test first encountered that failure before writing any
index object, then retried with room for exactly 507,812,500 bytes.
A table's nominal size in TB is a poor way to size the spill.

[The R2 measurement](shape-r2.json) read the 81-file parent and its
45-file replacement. These are the same 1,347,714,137 real rows.
It took eight GETs and 266,345 bytes of catalog and table metadata with
zero Parquet reads or PUTs. The actual spill path succeeded at each
reported length, reproduced the inventory digest, then refused one
byte less.

| Input layout | Data | Groups | Actual scratch | B per file | Projected TB at 256 MiB | Projected scratch per PB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before rewrite | 3.65 GB | 2,584 | 33,248 B | 410.5 | 29.4 | 9.12 GB |
| After rewrite | 3.60 GB | 1,439 | 19,676 B | 437.2 | 49.2 | 5.46 GB |

These projections hold average descriptor lengths, group density and
file sizes constant. They concern temporary disk only. After compaction
the file description grew slightly, but **total scratch fell 40.8%**.
Other metadata and query limits can stop a build or a search earlier.
The [size calculation](../../../INDEX-SCALE.md#which-layout-fits) keeps
the actual sample, the synthetic study and extrapolation separate.

### Do independent headers save traffic?

On private R2, the [original](change-r2.json) and [regional](regional-r2.json)
experiments used the same underlying 1,953,125 synthetic files and postings.
The optional format turns the combined header into compressed regional
pieces with a small parent. Conversion cost 3.98 MB in and 2.38 MB out
once, without rereading the postings. We repeated the
[original](flat-replay-r2.json) and [split](split-replay-r2.json) cases
when both sets of objects already existed. Every read and write payload
total repeated exactly. All 56 checks agreed on the physical group masks,
including late and old readers. No actual Parquet or Iceberg snapshot was
written in this comparison.

| Eight replacements | Directory | Update MB in / out | First / repeat seconds | Repeated GET / HEAD / PUT | Cold 512-hit index MB |
| --- | --- | ---: | ---: | ---: | ---: |
| Together | One | 6.29 / 3.42 | 3.73 / 2.98 | 8 / 7 / 7 | 6.00 |
| Together | Split | 3.11 / 1.83 | 2.56 / 2.46 | 9 / 8 / 8 | 6.35 |
| Scattered | One | 28.09 / 11.82 | 16.30 / 10.37 | 33 / 21 / 21 | 6.97 |
| Scattered | Split | 25.01 / 10.33 | 9.67 / 11.87 | 34 / 22 / 22 | 8.05 |

The 49.1% and 11.4% savings are for total update bytes. Each split
update added one GET and one PUT for the regional header pack.
The first split run reused some existing objects from the original
trial. On replay **every** conditional PUT found an existing object
and checked it with a HEAD. At the study's operation rates the replay
updates cost about $36.90 versus $42.12 per million together, and
$113.94 versus $119.16 per million scattered. Across the four entire
experiments, including setup, conversion and read checks, 4,992 GETs,
85 HEADs and 122 PUT attempts cost an estimated $0.00238. This excludes
storage and allowances. Elapsed time changed order for scattered writes.
Use the repeated bytes and operation counts to plan capacity.

Each cold, scattered 512-hit lookup spent all 512 logical GETs. The
split layout needed 5.8% or 15.4% more bytes to stay inside the same
request budget. The narrow searches used the same GET count and just
three additional bytes for the format marker. Repeating a lookup
needed no new index GETs. Repeated SQL may still read data.

For a workload of one such update followed by *N* independent cold
scattered reads, add the update traffic to *N* times the last column.
Using the unrounded counts, the first whole-number crossover is
**14** cold searches after a localized update or **five** after a
scattered one. This estimate excludes conversion, warm queries and
data columns. Prefer the existing layout when it fits and this workload
is dominated by cold readers. The split path targets directory growth
and frequent, localized changes.

The forced [regional MovieLens check](regional-movielens.json) used 32
partitions on 82 local files and all 32,000,204 real ratings. For 0, 1,
5, 1,080 and 102,929 matches the independent source arrays expected
0, 1, 5, 438 and 489 groups. Both engines agreed on the SQL answers.
A single hit read 180,420 data bytes versus 89,623,552 for a projected
scan. The common movie required every group and saved zero data bytes.
Warm native repeats needed zero new index requests. The original
four-partition MovieLens check remains a correctness control. Its
configuration differs, so its timings cannot isolate header layout.

### What fits at 7.81 million files?

**A query with 2,048 hits worked where a query with 512 hits stopped.**
The difference was how many parts of the index the reader had to open.

The [largest local run](regional-quad.json) built an index over 7,812,500
synthetic file descriptions, 31,250,000 groups, 2,048 partitions and 512
regions. It wrote and reread real index objects on disk. The reader
bound SQL and planned file ranges with ZeroLang. It did not download
Parquet rows. The traffic here is logical local I/O. Only the earlier
[1.95 million comparison](#do-independent-headers-save-traffic) used R2
for this layout.

| Matches on the initial version | Where they land | Cold index reads | MB read | Outcome |
| ---: | --- | ---: | ---: | --- |
| 0 | No partition | 65 | 2.46 | Empty selection |
| 1 | One partition | 68 | 2.61 | Complete |
| 2,048 | One partition | 69 | 2.69 | Complete |
| 2,048 | Eight partitions | 97 | 4.17 | Complete |
| 128 | 128 regions | 333 | 5.44 | Complete |
| 512 | All 512 regions | 66 | 2.51 | Refused before loading the regional headers |
| 2,048 | Every partition | 66 | 2.51 | Same refusal |

The concentrated searches took the direct partition path. The last two
needed every regional header. The map reported 17,379,819 decoded bytes,
above the 16,000,000-byte allowance. The reader could see the problem
before downloading the pieces. The 66 reads are the cost of **finding
out it cannot answer**. Returning zero would hide real matches.

| Replacements | Regions rebuilt / reused | Reads / writes | MB in / out | Local build s | Cold reads for 128 hits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 / 511 | 9 / 8 | 4.90 / 3.61 | 0.49 | 336 |
| 8 together | 1 / 511 | 9 / 8 | 4.90 / 3.61 | 0.51 | 336 |
| 8 scattered | 8 / 504 | 35 / 22 | 27.53 / 12.06 | 2.82 | 343 |
| 512 scattered | 512 / 0 | 1,088 / 706 | 646.71 / 621.58 | 177.24 | 512 |

Each change started from the same parent and reversed group order in
the replacements. Reads and bytes include discovering the parent root.
The timer starts after discovery and stops before the reader checks.
Eight scattered replacements cost **4.65×** the combined traffic of
eight together. Replacing one file in every region cost 1.27 GB of
index traffic. It also left the 128-hit search **zero request headroom**.
The two roots, 139 page reads, 128 regional header reads and 243 list
reads used exactly 512 requests for 5.58 MB. The prior version needed
333 requests for 5.44 MB. Bytes alone miss the risk.

Both selection paths agreed on 33 complete plans and ten explicit
refusals, including the versions before and after the four updates
and checks while behind. Every admitted selection matched the independent
file and row group oracle. Warm repeats on the shared reader made zero
additional index requests. The same old pins stayed readable.

**Three independent limits appeared.**

1. The default 256 MiB of temporary space ran out before any index
   objects were written. The retry allowed exactly 1,015,625,000 bytes
   of scratch. Up to 32 spill handles were open and the largest partition
   contained 3,815 files. The successful spill took 50.17 s. The index
   build then took 1,660.53 s, including readback of the new headers.
2. The original single-directory encoder, running on the same immutable
   inputs, hit its 16 MB limit. It had already read 463.29 MB and written
   498.93 MB of detached objects in 115.22 s. It published no root. The
   cheap lower bound cannot predict the exact serialized size. A service
   would need to account for failed work and recover unreachable objects.
3. The split version stored the headers in three packs totaling 7.14 MB,
   with a 40,802-byte map and a separate 2.33 MB partition root. Each
   piece fit. A query can still exceed its combined decoded allowance or
   run out of requests. No reader limits changed for this test.

This is the point to stop doubling the local fixture. [At the measured
R2 density](../../../INDEX-SCALE.md#which-layout-fits), a petabyte would
have roughly **13×** as many row groups and more keys per group. The
largest immediate uncertainty is the distribution of matching groups
and changed files on a real table. A larger synthetic byte label cannot
resolve that uncertainty.
