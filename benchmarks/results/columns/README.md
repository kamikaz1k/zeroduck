# Independent keys and two-column WHERE

[Results](tables.md) · [Checks](validation.log) · [Queries](../../columns.sh) · [Run again](../../column_reads.sh)

All workloads group by RegionID and aggregate ResolutionWidth on the same
eight original ClickBench shards. Each comparison checks the entire ordered
CSV including COUNT(*), SUM, COUNT(measure), MIN, MAX and unreduced AVG.
A fresh Linux ARM64 reader and a resident DuckDB 2.0.1 CLI alternate
order inside the same container. Wall time includes writing CSV to tmpfs
on both sides. Round zero is excluded. The tables show seven-run medians
and the median of paired DuckDB / reader times. Cache state was uncontrolled.

| Case | WHERE |
|---|---|
| prefix | URL starts with http:// |
| model | MobilePhoneModel in iPad or iPhone |
| width | ResolutionWidth >= 1280 |
| and | prefix AND width |
| or | model OR ResolutionWidth < 800 |
| four | prefix AND model, four distinct column roles |

URL is a BLOB. DuckDB uses decode(URL) for starts_with, including UTF-8
validation. ZeroLang works on bytes. Treat this as a workload comparison.
The model and width queries avoid that conversion. Logs record input hashes,
SQL and the reference output hash. The old harness printed an unused join
binary hash first. The table reader hash follows the DuckDB hash. CSV
engine label `join` refers to the table reader in these trials.

## Implementation findings

[First grouping run](first-columnsGroup.csv) · [First compound run](first-columnsMulti.csv) · [Final groups](final-columnsGroup.csv) · [Final compound](final-columnsMulti.csv) · [Four columns](final-columnsFour.csv)

The [first grouping build](../../../experiments/independent.hex) kept a
mask and reused the existing compact reference region. An all-present
fast path initially bypassed the mask. The new group pass consumes the
mask on both required and nullable pages. An empty first selection skips
the next predicate for AND. OR still needs that predicate even when
statistics rule out all matches on the first column.

The [first compound build](../../../experiments/compound.hex) evaluated
every secondary expression through the general loop. Loading one cutoff
and mask once per page brought the eight-worker OR query from 33.42 to
26.29 ms and AND from 136.47 to 132.18 ms across separate runs. DuckDB
also varied. The changes were not interleaved against each other. The
serial OR result remains close to parity. Further gains should target
predicate order and mask consumption, especially where selection is sparse.

[Tests](../../../tests/column_filters.py) cover three codecs, dictionary
and PLAIN, required and optional pages, aliases, empty groups, all-NULL
measures, limits, both parallel schedulers and cross-column Boolean logic.
Damage tests are existing regression probes. They do not establish safety
for arbitrary files. The extra operators are positional and restricted to
two filter expressions and one integer grouping key.
