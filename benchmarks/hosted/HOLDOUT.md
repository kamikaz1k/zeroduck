# Does the result survive a different workload?

Frozen protocol for the [generalization review](../single_node/GENERALIZATION.md).
The reader under test is the unmodified `text` image from `cf2953c`
(SHA-256 `50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107`).
Use the same pinned Linux ARM64 release CLIs of DuckDB 2.0.1 and Iceblood
0.5.0 as the [primary study](../single_node/README.md). Keep this study
separate. The controls target suspected weak spots. They are a poor sample
of all analytical SQL.

## Before timing

Use a fresh four-CPU Linux ARM64 guest with 5 GiB for the job and no swap.
Run fresh native processes with CSV to a local file, including startup and
teardown. Use a common file list and the same affinity, memory, CLI settings,
and time boundary as `all4`. The ZeroDuck shell and persistent sessions are
out of scope. Compare complete results to independent integer and byte
calculations on source values. Record a preflight for each engine even if
another fails. Allow 150 seconds per process. Keep all failures in the report.
Only time cases for which all three agree. Rotate through the six engine
orders twice. Recheck every sample. Publish each median and counts of trials.
Sum medians only in matched subsets. Never pool query copies as independent
evidence of a general speedup.

## New data source · 16 scan cases

Use all 2,075,259 rows of [Individual Household Electric Power Consumption](https://doi.org/10.24432/C58K54)
by G. Hebrail and A. Berard, UCI Machine Learning Repository (2006),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Convert the
semicolon-delimited file into four Parquet layouts in source order with
eight pieces each. Use Snappy or Zstandard, each with dictionaries enabled
or disabled. Leave the writer free to fall back to plain values. Retain
missing measurements as NULL, express active power as exact integer watts
and preserve original date bytes. Use recording time plus date as a
high-cardinality byte string. Query each layout with these same statements.

```sql
SELECT count(*), sum(watts), count(watts), min(watts), max(watts) FROM t WHERE watts >= 1000;
SELECT count(DISTINCT watts) FROM t;
SELECT count(DISTINCT day_label) FROM t;
SELECT count(*) FROM t WHERE contains(decode(stamp_label), '2009');
```

## Synthetic joins · 14 cases

Use 1,048,576 fact rows with a signed measure and 65,537 non-NULL
dimension keys numbered from zero. Include NULL keys on both sides,
missing matches, NULL measures and NULL group attributes. Encode signed
64-bit keys in uncompressed plain Parquet. Compare these layouts without
changing the logical matches.

| Layout | Fact files | Dimension key map |
|---|---:|---|
| Consecutive | 16 | k |
| Span 131,072 | 16 | 2k, last key mapped to 131,071 |
| Span 131,073 | 16 | 2k |
| Sparse | 15, 16, 17 | 65,537k + 17 |
| Skew and unequal duplicates | 16 | Same sparse map, most matches in a small key set, some keys with additional rows |

Keep file sizes uneven. For each layout, test both a scalar aggregate and
a grouping by an independent dimension attribute.

```sql
SELECT count(*), sum(f.reading), count(f.reading), min(f.reading), max(f.reading)
FROM t f JOIN d ON f.station = d.ref_id;

SELECT d.band, count(*), sum(f.reading), count(f.reading)
FROM t f JOIN d ON f.station = d.ref_id GROUP BY d.band ORDER BY 1;
```

## What counts as evidence

If the ranking changes across encoding, key spacing or file count, report
where it changes. Identical outputs on remapped data check execution as
well as binding. This test cannot separate implementation choices from
all machine effects or establish correctness outside the measured cases.
No reader changes may follow inspection of these results within this run.
