# What runs out first, paths or working memory?

**29 December 2026 · Local diagnostic**

[Execution plan](../../../TPCH-PB-PLAN.md#streaming-and-spilling) · [Sample](README.md) · [DuckDB profile totals](spill-control.json)

The two limits are independent. A scalar count needs one running total even
when its file list is enormous. An exact grouped count can run out of room
on a single machine before the first million groups. These checks exercise
the existing reader and a DuckDB control. The experimental index was off.

**Follow-up.** The opt-in [streaming reader](../stream/README.md)
passed both boundaries together. Full counts and rankings matched DuckDB.
The measurements below preserve the original argument-based control.

## File list

In the Linux ARM64 guest, the [release SQL image](images.sha256) counted
4,194,240 rows from 65,535 occurrences of the same 64-row Parquet file.
At 65,536 and 65,537 occurrences it returned status 2 with no output.
This test isolates the argument count with very short paths. It measures
neither discovery nor storage performance. OS argument bytes can run out
earlier for real paths. The 1,024-path limit is a separate bound on the
experimental selector.

## Grouping

Both the 49-file and 1,024-file versions of the same 6,001,215 LINEITEM
rows returned a total of 229,577,310,901.20 for the price column and
200,000 for a separate scalar distinct count. With the following grouped
query, restricting part IDs to 131,071 or 131,072 distinct groups succeeded.
At 131,073 groups, or with the filter removed, both layouts failed with
status 2 and no rows.

```sql
SELECT l_partkey, count(*) FROM t
WHERE l_partkey <= 131073
GROUP BY l_partkey
ORDER BY 2 DESC, 1 LIMIT 10;
```

**Ranking at file boundaries is unsafe.** We ran the unfiltered query
on each of the 49 files. Part 49981, the global winner with 57 rows, never
appeared in a local top 10. Only three of the ten true winners appeared
in any shortlist. Summing only the shortlisted counts and reranking
returned zero of the ten correct keys. Independently counting every key
with NumPy confirmed this, including the same ascending key tiebreaker.

We then split keys into two disjoint ranges, up to 100,000 and above
100,000. Both ZeroDuck queries scanned the same files. Merging their two
top tens recovered all ten results, since each key had all its rows in
one range. This diagnostic rereads the input. A production spill should
send partial counts to local partitions on the first pass. Finalize each
key before ranking. Exact distinct has a related trap. Per-file distinct
counts totaled 4,487,567 for just 200,000 globally distinct part IDs.

## DuckDB control

DuckDB 2.0.1 on the host, one thread, 49 local files, fresh in-memory
connection per measurement, private temporary directory, 256 MiB scratch
limit. One warm-up per budget followed by seven measurements per budget
in alternating order. All 16 runs matched the full top ten. Numbers are
medians from the engine's JSON profile on the unfiltered query.

| Configured memory | Time | Bytes spilled | Peak temp directory |
|---|---:|---:|---:|
| 64 MiB | 145 ms | 0 | 0 |
| 16 MiB | 350 ms | 49.84 MiB | 78.38 MiB |

The smaller budget took 2.41× as long. Both the memory budget and the
spill behavior changed. This comparison does not predict ZeroDuck spill
speed or remote latency. Configured memory is distinct from process RSS.
An exploratory 12 MiB run failed to allocate memory, even with scratch
available. A spill path still needs a minimum working set.

## Recheck

Use the [small sample setup](../../tpch/README.md#check-the-index-reader).
In the offline guest, run from a private directory with a copy of
`/inputs/tpch-small/sql` and the `sf1` and `window` directories.
Change the filter bound or omit it to check each case.

```bash
stmt='SELECT l_partkey,count(*) FROM t WHERE l_partkey<=131073 GROUP BY l_partkey ORDER BY 2 DESC,1 LIMIT 10;'
taskset -c 0-3 ./sql --sql "$stmt" '' '' sf1/*.parquet
taskset -c 0-3 ./sql --sql "$stmt" '' '' window/*.parquet
cp /inputs/tpch-small/bounds/nulls.parquet p
for n in 65535 65536 65537; do
  mapfile -t files < <(awk -v n="$n" 'BEGIN{for(i=0;i<n;i++)print "p"}')
  taskset -c 0-3 ./sql --sql 'SELECT count(*) FROM t;' '' '' "${files[@]}"
done
```

For the control, create a DuckDB view `t` over `sf1/*.parquet`, set
`threads=1`, `memory_limit` and `max_temp_directory_size`, then enable JSON
profiling and set a fresh profile output path. Fetch the complete result.
Compare the [recorded SQL, expected rows and raw counters](spill-control.json)
using `query.total_time`, `system.total_bytes_spilled` and
`system.peak_temp_dir_size`. The recorded times are milliseconds.
