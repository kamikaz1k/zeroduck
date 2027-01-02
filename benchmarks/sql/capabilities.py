"""Small, explicit DuckDB read queries for the project capability table.

No code from here runs in the ZeroDuck reader or in a timed benchmark.
All statements assume the five bundled orders unless a file list is shown.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from sql.report import SHARED

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT/"benchmarks/results/sql-compact/checks/shared-capabilities.json"
DEMO = ROOT/"examples/orders.parquet"


@dataclass(frozen=True)
class Row:
    phase: int
    feature: str
    scope: str
    works: str = ""
    gap: str = ""
    old: bool = False
    previous: str = "Open"


# "Working" is scoped to the named operation, never to an entire SQL grammar.
ROWS = [
    Row(1, "Original filtered aggregate", "COUNT(*) and SUM over one integer filter.",
        "SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000", old=True),
    Row(1, "SQL parsing and binding", "Mixed case, whitespace, quoted fields, schema lookup. No comments.",
        'seLECT  sum("Amount") FROM t WHERE CUSTOMER_ID >= 1000',
        "SELECT /* total */ sum(amount) FROM t", previous="Template"),
    Row(1, "Parquet input", "Bound table t or a literal list matching the supplied files. No SQL glob expansion.",
        "SELECT count(*) FROM read_parquet(['orders/orders.parquet'])",
        "SELECT count(*) FROM read_parquet('orders/*.parquet')", previous="t only"),
    Row(2, "Integer aggregates", "COUNT(*), COUNT(column), SUM, MIN and MAX in projection order over one measure.",
        "SELECT max(amount), count(*), min(amount), sum(amount), count(amount) FROM t", previous="Fixed pair"),
    Row(2, "Exact distinct counts", "One integer or byte key. Scalar filters must target that key.",
        "SELECT count(DISTINCT customer_id) FROM t WHERE customer_id BETWEEN 999 AND 1050",
        "SELECT count(DISTINCT region) FROM t WHERE amount > 0"),
    Row(2, "Ranges and sets", "Signed integer comparisons, BETWEEN and IN. Up to 16 terms per packed integer predicate.",
        "SELECT count(*) FROM t WHERE customer_id BETWEEN 999 AND 1050 AND region IN ('US','CA')"),
    Row(2, "String matching", "Byte comparisons, IN, starts_with, contains and selected LIKE patterns. No general wildcards.",
        "SELECT count(*) FROM t WHERE starts_with(region,'C') OR contains(region,'S')",
        "SELECT count(*) FROM t WHERE region LIKE '_A'"),
    Row(2, "Count by one key", "Group by one integer or byte key. Count rows or distinct integer values.",
        "SELECT region,count(DISTINCT customer_id) n FROM t GROUP BY region ORDER BY n DESC"),
    Row(2, "Two-key grouping", "Ranked counts with an integer key and a filtered byte key. No arbitrary key list.",
        "SELECT customer_id,region,count(*) n FROM t WHERE region <> '' GROUP BY 1,2 ORDER BY n DESC LIMIT 10",
        "SELECT amount,region,customer_id,count(*) n FROM t GROUP BY 1,2,3 ORDER BY n DESC"),
    Row(2, "Ordering and limits", "Descending counts by expression, ordinal or alias. Limited tie ordering. No OFFSET.",
        "SELECT region,count(*) n FROM t GROUP BY 1 ORDER BY n DESC LIMIT 1",
        "SELECT region,count(*) n FROM t GROUP BY 1 ORDER BY n DESC LIMIT 1 OFFSET 1"),
    Row(2, "Ranked subqueries", "A matching outer projection can format the winning keys. No general derived tables.",
        "SELECT '0x'||hex(region),n FROM (SELECT region,count(*) n FROM t WHERE region <> '' GROUP BY 1 ORDER BY n DESC LIMIT 2) ORDER BY n DESC",
        "SELECT count(*) FROM (SELECT * FROM t WHERE amount > 0) x"),
    Row(3, "Boolean expressions", "Multiple columns and selected AND/OR chains. General precedence and parentheses remain open.",
        "SELECT count(*) FROM t WHERE amount > 0 AND region = 'CA' OR customer_id IS NULL",
        "SELECT count(*) FROM t WHERE region = 'CA' OR (amount < 0 AND customer_id > 1000)", previous="One test"),
    Row(3, "NULL handling", "NULL-aware counts and sums, NULL groups and integer NULL tests. No byte-key IS NULL.",
        "SELECT count(*),sum(amount) FROM t WHERE amount IS NULL",
        "SELECT count(*) FROM t WHERE region IS NULL", previous="Implicit"),
    Row(3, "Formatting and casts", "Selected hex, concatenation and VARCHAR result forms. No general CAST.",
        "SELECT concat(sum(amount),'/',count(amount)) FROM t",
        "SELECT sum(CAST(amount AS DOUBLE)) FROM t"),
    Row(3, "Row projection", "Column lists, SELECT * and row results remain open.",
        gap="SELECT customer_id,region FROM t"),
    Row(3, "Distinct rows", "SELECT DISTINCT is separate from COUNT(DISTINCT).",
        gap="SELECT DISTINCT region FROM t"),
    Row(3, "Multiple measures", "Combining independent numeric columns in a single aggregate list.",
        gap="SELECT sum(amount), min(customer_id) FROM t"),
    Row(3, "Grouped measures and HAVING", "Join aggregates can group a fact measure by one dimension attribute. Single-table grouped SUM and HAVING remain open.",
        "SELECT b.amount,sum(a.amount) FROM t a JOIN t b ON a.customer_id=b.customer_id GROUP BY 1 ORDER BY 1",
        gap="SELECT region, sum(amount) FROM t GROUP BY region HAVING sum(amount)>50"),
    Row(3, "AVG and other aggregates", "AVG, aggregate FILTER clauses, quantiles and statistical functions.",
        gap="SELECT avg(amount) FILTER (WHERE amount > 0) FROM t"),
    Row(3, "Computed expressions", "Arithmetic, CASE, COALESCE and general scalar functions.",
        gap="SELECT sum(CASE WHEN region = 'CA' THEN coalesce(amount,0)*2 ELSE 0 END) FROM t"),
    Row(3, "Dates and timestamps", "Calendar literals, casts and date operations.",
        gap="SELECT count(*) FROM t WHERE DATE '2026-01-01' + INTERVAL 1 DAY > DATE '2026-01-01'"),
    Row(4, "SQL joins", "One inner equijoin on a signed integer key. Bind d or self-join one file. Aggregates only.",
        "SELECT count(*) FROM t a JOIN t b ON a.customer_id=b.customer_id",
        "SELECT count(*) FROM t a LEFT JOIN t b ON a.customer_id=b.customer_id"),
    Row(4, "CTEs", "WITH and recursive common table expressions.",
        gap="WITH c AS (SELECT amount FROM t) SELECT sum(amount) FROM c"),
    Row(4, "Subquery predicates", "Scalar and correlated subqueries, IN (SELECT ...) and EXISTS.",
        gap="SELECT count(*) FROM t WHERE amount > (SELECT avg(amount) FROM t)"),
    Row(5, "Window functions", "OVER, PARTITION BY and QUALIFY.",
        gap="SELECT region,row_number() OVER (PARTITION BY region ORDER BY amount) rn FROM t QUALIFY rn=1"),
    Row(5, "Set operations", "UNION, INTERSECT and EXCEPT.",
        gap="SELECT count(*) FROM t UNION ALL SELECT count(*) FROM t"),
    Row(5, "Grouping sets", "ROLLUP, CUBE and GROUPING SETS.",
        gap="SELECT region,count(*) FROM t GROUP BY ROLLUP(region)"),
    Row(5, "Nested values", "Lists, structs, maps and UNNEST.",
        gap="SELECT unnest([amount,customer_id]) FROM t"),
]


def examples():
    for i,row in enumerate(ROWS):
        for name,sql in (("works",row.works),("gap",row.gap)):
            if sql:
                yield i,name,sql


def checked():
    from sql.report import RELEASE, V47
    report = json.loads(REPORT.read_text())
    assert report["v47"] == V47 and report["single"] == RELEASE and report["release"] == SHARED
    assert report["duckdb"] == "2.0.1" and report["fixture"] == sha256(DEMO.read_bytes()).hexdigest()
    assert len(set(row.feature for row in ROWS)) == len(ROWS)
    for (i,kind,sql),record in zip(examples(),report["checks"],strict=True):
        assert record["feature"] == ROWS[i].feature and record["sql"] == sql
        assert record["before"] == (kind == "works" and ROWS[i].old)
        assert record["single"] == (kind == "works" and " JOIN " not in sql)
        assert record["now"] == (kind == "works")
        assert isinstance(record["answer"],list) and record["answer"]
    return [dict(phase=row.phase,feature=row.feature,scope=row.scope,works=row.works,gap=row.gap,
                 before="Working" if row.old else row.previous,added=bool(row.works and not row.old),
                 now="Limited" if row.works and row.gap else "Working" if row.works else "Open")
            for row in ROWS]


PAGE = ROOT/"engine/sql/CAPABILITIES.md"


def markdown(rows):
    working = sum(bool(r["works"]) for r in rows)
    gaps = sum(bool(r["gap"]) for r in rows)
    sections = [
        "Parsing and file binding",
        "Analytical SELECT",
        "Expressions, measures and rows",
        "Relations",
        "Advanced analytics",
    ]
    lines = [
        "# ZeroDuck read SQL compared with DuckDB",
        "",
        "This table records the earlier shared SQL reader on the five orders.",
        "The [native CLI](native/README.md) now accepts larger lists and projections,",
        "including multiple conjunctive membership tests on a join key. See the",
        "[three-engine plan tests](../../benchmarks/results/partitioned/README.md)",
        "for current limits versus DuckDB and Iceblood. The separate",
        "[analytical worker pool](analytics/README.md) supports multiple indexed",
        "keys, computed projections, grouped measures, AVG and HAVING on a",
        "single table. Its [measured results](../../benchmarks/results/analytics/README.md)",
        "use a different reader and workload.",
        "",
        "The original ZeroDuck SQL prompt accepted one fixed aggregate template.",
        "The current reader parses, binds, plans and executes all [18 selected queries](../../benchmarks/sql/cases.tsv)",
        "in ZeroLang. Previously, none of the 18 worked through SQL. All 14",
        "[additional queries](../../benchmarks/sql/other.tsv) now work in equivalent forms.",
        "See the [benchmark](../../benchmarks/results/sql-compact/README.md) for timing and data limits.",
        "",
        "**Working** means the stated operation works. **Limited** means the",
        "examples include both a working form and a form the reader rejects.",
        "**Open** means the tested operation is missing. Before refers to the",
        "v47 SQL prompt. Its fixed pair was COUNT(*) and SUM, with one",
        "integer comparison. It skipped NULLs in SUM but could not test",
        "IS NULL in SQL. The positional readers have separate capabilities.",
        "Every example is valid in DuckDB 2.0.1.",
        "",
        "The [five orders](../../examples/orders.sql) exercise these boundaries.",
        f"Among {working+gaps} deliberately chosen statements, v47 matched one, the single-table",
        f"SQL reader matched 14 and the current reader matched {working}. The other {gaps}",
        "returned status 2 with no output. See the [join tests and timings](../../benchmarks/results/sql-compact/README.md).",
        "Those counts measure this test set only. They do not estimate SQL coverage.",
        "",
        "[All SQL examples and answers](../../benchmarks/results/sql-compact/checks/shared-capabilities.json) · "
        "[SQL reference](README.md) · [Plan](../../PLAN.md) · [Interactive table](../../PROGRESS.html#sqlCapabilities)",
        "",
    ]
    for phase,title in enumerate(sections,1):
        lines.extend([f"## {phase}. {title}", "",
                      "| Capability | Before | Now | Scope or remaining gap |",
                      "|---|---|---|---|"])
        for item in rows:
            if item["phase"]==phase:
                lines.append("| {feature} | {before} | **{now}** | {scope} |".format(**item))
        lines.append("")
    lines.extend([
        "## What the syntax table leaves out", "",
        "- The [default direct reader](adaptive/README.md) can finish one-key",
        "  integer `COUNT(*)` groups and integer aggregate joins that outgrow",
        "  its in-memory tables. It uses local scratch and may reread the inputs.",
        "  Grouped distinct counts, strings and compound keys retain separate",
        "  limits. [All 335 boundary and transformation cases](../../benchmarks/results/adaptive/README.md)",
        "  matched the independent answers on the automatic and forced-general",
        "  paths, DuckDB 2.0.1 and Iceblood 0.5.0.",
        "- The prompt and `./zeroduck -q` accept the same SELECT statements.",
        "  All 72 [launch checks](../../benchmarks/results/sql-compact/checks/shared-cli.log) passed across both entry points,",
        "  with `FROM t` and explicit ordered paths for all 18 queries.",
        "  Another 60 [join checks](../../benchmarks/results/sql-compact/checks/shared-join-cli.log)",
        "  cover both entry points for 18 benchmarks and 12 variations.",
        "- Supply trusted, schema-compatible local Parquet files. GitHub aliases",
        "  fetch pinned blobs into a local cache before execution. Remote ranges",
        "  require the separate [R2 research adapter](../../benchmarks/remote_stream/README.md).",
        "  The regular reader has no SQL catalog, CSV, JSON or DuckDB storage reader.",
        "- The current SQL path targets flat signed integers and bytes.",
        "  The positional interface has separate [floating-point](../../README.md#float-and-double-measures),",
        "  [fixed-point](../../README.md#fixed-point-decimals), [two-measure](../../README.md#two-measures-with-a-shared-filter)",
        "  and [filtered join](../../README.md#filtered-inner-join) paths.",
        "- The [separate streaming mode](stream/README.md) accepts a counted input",
        "  list and spills `COUNT(*)` by one integer key. It runs one statement",
        "  at a time. The regular reader keeps its in-memory limits. There is no",
        "  general cost-based optimizer, SQL EXPLAIN or reusable prepared statement.",
        "- `--r2-pin` accepts one signed INT32 `feature_id` equality on the",
        "  three-column study schema. It streams selected row groups into one",
        "  scalar count or sum query, or groups counts by one integer key with",
        "  optional ranking and spill. It requires a prepared, verified snapshot.",
        "  The [isolated worker option](../../benchmarks/elastic/README.md) returns",
        "  counts directly. It can restart from an optional coordinator disk log.",
        "  Both paths read from R2 without writing query state there.",
        "- The [dedicated worker pool](../sql/exchange/README.md#distributed-sql-on-pinned-tables)",
        "  can also deduplicate and sort a signed integer key. Inner joins on",
        "  one or two pinned inputs can return matching keys, distinct keys, pair",
        "  counts and grouped counts ranked by frequency. Either side can choose",
        "  `cell_id` or `value_count`. A join still cannot project a non-key field.",
        "  This opt-in Linux ARM64 path has a separate grammar and resource limits.",
        "",
        "## Recheck the table", "",
        "From the root after [tool setup](../../README.md#recreate-the-local-tools), run",
        "",
        "```sh",
        "bash tests/sql/layout.sh",
        ".tools/zero pack --file engine/table.hex --out .build/v47 --executable",
        ".venv/bin/python tests/sql/check_capabilities.py",
        "```",
        "",
        "On macOS the default uses Docker. Pass `--apple` for the existing",
        "benchmark guest. The test compares row values, handles tied counts,",
        "checks expected rejections and verifies the saved table. After an",
        "intentional change, update the [examples](../../benchmarks/sql/capabilities.py),",
        "then run the same test with `--save` and refresh the dashboard.",
        "",
        "DuckDB references include [SELECT](https://duckdb.org/docs/2.0/sql/query_syntax/select.html),",
        "[FROM and JOIN](https://duckdb.org/docs/2.0/sql/query_syntax/from.html),",
        "[aggregate functions](https://duckdb.org/docs/2.0/sql/functions/aggregates.html)",
        "and [Parquet](https://duckdb.org/docs/2.0/data/parquet/overview.html).",
    ])
    return "\n".join(lines)+"\n"
