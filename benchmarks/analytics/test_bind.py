"""Native SQL binding, including type and cardinality failures before data I/O."""

import struct
import subprocess
import sys

from qa_wire import ACTIVE_FIELDS, NAME_BYTES, STATEMENT_BYTES, routing, schema, statement, validate_size

FIELDS = [
    ("region", "string"),
    ("product_category", "string"),
    ("revenue", "int32"),
    ("quantity", "int64"),
    ("account", "int32"),
    ("extra", "string"),
]
SCHEMA = schema("sales", FIELDS, 1)
SALES = """SELECT region, product_category, SUM(revenue), AVG(quantity)
 FROM sales WHERE region IN ('US','UK') AND revenue > 100
 GROUP BY region, product_category HAVING SUM(revenue) > 10000
 ORDER BY SUM(revenue) DESC LIMIT 20"""


def suite(invoke):
    cases = 0

    def bind(sql, header=SCHEMA, ok=True, *, reason=2):
        nonlocal cases
        rc, plan = invoke(statement(header, sql))
        assert rc == (0 if ok else reason) and (ok or not plan), (
            sql[:200],
            rc,
            len(plan),
        )
        if ok:
            validate_size(plan)
        cases += 1
        return plan

    def words(plan, offset=0, n=8):
        return struct.unpack_from(f"<{n}q", plan, offset)

    plan = bind(SALES)
    assert words(bind("select revenue from sales order by 1 limit 4097"), 88, 1) == (4097,)
    assert words(bind("select revenue from sales order by 1"), 88, 1) == (-1,)
    assert words(bind("select revenue,count(*) from sales group by 1 order by 1 limit 5000"),
                 72, 3) == (0, 0, 5000)
    assert words(plan, 0, 16) == (6, 1, 30, 2, 2, 2, 68, 2, 10000, 3, 1, 20, 192, 0, 2, (16 << 32) + 3)
    assert routing(plan) == ([1, 2, 3, 4], [2710, 2718])
    assert words(plan, 384) == (3, 0, 0, 0, 22, 128, 1, 0)
    assert words(plan, 448) == (4, 0, 0, 0, 25, 160, 2, 0)
    assert words(plan, 1024) == (1, 17, 2, 0, 0, 0, 0, 0)
    assert words(plan, 1088) == (3, 68, 1, 2, 0, 0, 0, 0)
    assert words(plan, 2048, 6) == (983040, 2, 983043, 2, 100, 0)
    assert plan[3072:3078] == b"US\x00UK\x00"
    assert plan == bind(SALES.replace("region, product_category HAVING", "1,2 HAVING") + ";")
    assert routing(bind("SELECT count(*) FROM sales")) == ([], [])
    plan = bind(
        "select count(region), sum(quantity * revenue), count(revenue-2) "
        "from sales where quantity between -10 and 0"
    )
    assert words(plan, 320) == (4, 42, 3, 1, 22, 32, 2, 0)
    assert words(plan, 384) == (3, 45, 2, 0, 21, 64, 1, 0)
    assert words(plan, 2048, 4) == (-10, 0, 0, 0)
    plan = bind(
        "select region as loc, avg(revenue) as meanval from sales where "
        "starts_with(extra,'') and contains(extra,'b') GROUP BY loc "
        "having meanval > 100 order by meanval DESC,1 LIMIT 5;"
    )
    assert words(plan, 48, 6) == (68, 1, 100, 2, 1, 5)
    plan = bind("""SELECT "REGION", revenue + 2 from sales where region is not null
                   and region = 'Aa' or region = 'BB' """)
    assert routing(plan) == ([1, 3], []) and words(plan, 1152 + 32, 1) == (1,)
    assert words(plan, 1024 + 8, 1) == (16,)
    assert routing(bind("select region from sales where region in ('Aa','BB','Aa')")) == (
        [1],
        [2112],
    )
    plan = bind(
        "SELECT region FROM sales where quantity in (-9223372036854775808,9223372036854775807) "
        "and revenue<>-1"
    )
    assert words(plan, 2048, 5) == (-(1 << 63), 0, (1 << 63) - 1, 0, -1)
    plan = bind(
        "select quantity from sales where account in (-3,0,77,-3)", schema("sales", FIELDS, 5)
    )
    assert routing(plan) == ([4, 5], [-3, 0, 77])
    wide = schema("t", [(f"f{i}", "int32") for i in range(63)], 63)
    assert routing(bind("SELECT f0, f62 FROM t where f62 = -3", wide)) == ([1, 63], [-3])
    wide = schema("t", [(f"f{i}", "int32") for i in range(512)], 512)
    plan = bind("SELECT f0, f62, f63, f255 FROM t WHERE f511 = -3", wide)
    assert routing(plan) == ([1, 63, 64, 256, 512], [-3])
    for pos, value in ((0, 1), (63, 0), (64, 2), (513, 1)):
        damaged = bytearray(plan)
        damaged[-4096 + pos] = value
        try:
            routing(damaged)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid wide projection")
    # Simultaneously fill the schema, long-name and SQL regions. For
    # this wire guard the binder sees all fields even if most are unused.
    cols = [(f"f{i}", "int32") for i in range(ACTIVE_FIELDS)]
    padded = f"SELECT f0,f{ACTIVE_FIELDS-1} FROM t".ljust(STATEMENT_BYTES - 1)
    for delta in (-1, 0, 1):
        cols[1:4] = [(c * (STATEMENT_BYTES - 1 + (delta if c == "a" else 0)), "int32")
                     for c in "abc"]
        wide = schema("t", cols, 1)
        assert struct.unpack_from("<I", wide, 12)[0] == NAME_BYTES + delta
        if delta <= 0:
            assert routing(bind(padded, wide)) == ([1, ACTIVE_FIELDS], [])
        else:
            try:
                statement(wide, padded)
            except ValueError as exc:
                assert "name pool" in str(exc)
            else:
                raise AssertionError("oversized active names accepted")
            # Bypass the host check. An invalid name grant must fail
            # before the extended descriptors are read.
            assert invoke(wide[:20480]) == (2, b"")
            cases += 1
    # Cross a type/width/selection page and the old discovery tag. A
    # genuine field must never be confused with the discovery protocol.
    for width in (513, 1445, 4095, 4096, 4097, 8193, 32768):
        wide = schema("t", [(f"f{i}", "int32") for i in range(width)], width)
        plan = bind(f"SELECT f0, f62, f63, f255 FROM t WHERE f{width-1} = -3", wide)
        assert routing(plan) == ([1, 63, 64, 256, width], [-3])
        assert len(plan) == 8192 + 3*((width // 4096)+1)*4096
        for bad in (plan[:-1], plan + bytes(4096)):
            try:
                routing(bad)
            except ValueError:
                pass
            else:
                raise AssertionError("incorrect field page length")
    name = "long_" * 40
    long_header = schema("t", [(name, "int32"), ("b", "string")], 1)
    sql = f'SELECT "{name}" FROM t'
    assert routing(bind(sql, long_header)) == ([1], [])
    bind(f'SELECT b AS "{name}" FROM t', long_header, False)
    for offset in (0, 4095, len(long_header), 0xffffffff):
        bad = bytearray(statement(long_header, sql))
        struct.pack_into("<I", bad, 76, offset)
        assert invoke(bad) == (2, b"")
        cases += 1
    bad = bytearray(statement(long_header, sql))
    bad[len(long_header) - 1] = 1
    assert invoke(bad) == (2, b"")
    cases += 1
    fields = [
        ("k", "date32[day]"),
        ("a", "decimal128(18, 2):int64"),
        ("b", "int32"),
        ("s", "string"),
    ]
    calendar, money = (schema("v", fields, i) for i in (1, 2))
    prefix = "select count(*) from v where "
    for value, epoch_day in [
        ("date '0001-01-01'", -719162),
        ("date '1969-12-31'", -1),
        ("date '1970-01-01'", 0),
        ("cast('2000-02-29' as date)", 11016),
        ("date '2000-01-31' + interval 1 month", 11016),
        ("date '2000-03-01' - interval '1' day", 11016),
        ("date '9999-12-31'", 2932896),
    ]:
        assert routing(bind(prefix + "k=" + value, calendar)) == ([1], [epoch_day])
    for sql, keys in [
        ("a=.05", [5]),
        ("a=-.0500", [-5]),
        # Conservative candidate. The scan retains the fractional remainder.
        ("a=0.0501", [5]),
        ("a in (0.10, -.05, .1)", [-5, 10]),
        ("a in (0.10, NULL)", []),
        ("not (a=.05)", []),
        ("a=.05 or b=3", []),
        ("a=b", []),
    ]:
        assert routing(bind(prefix + sql, money))[1] == keys, sql
    assert routing(bind("select case when a=.05 then b else 0 end from v", money)) == (
        [2, 3],
        [],
    )
    bind(prefix + "(" * 16 + "b=1" + ")" * 16, calendar)
    bind("select " + "(" * 24 + "a" + ")" * 24 + " from v", calendar)
    for levels in (32, 33, 64, 1024):
        bind(prefix + "(" * levels + "b=1" + ")" * levels, calendar)
        bind(prefix + "not " * levels + "b=1", calendar)
        bind("select " + "(" * levels + "a" + ")" * levels + " from v", calendar)
    for length in (5039, 5040, 5120, 65535 - len("select count(*) from sales where region = ''")):
        expanded = bind("select count(*) from sales where region = '" + "A" * length + "'")
        assert (len(expanded) > 8192) == (length > 5039)
    bind("select " + "+".join(["a"] * 2048) + " from v", calendar)
    for bad in [
        "k=date '0000-01-01'",
        "k=date '1900-02-29'",
        "k=date '2001-13-01'",
        "k=date '2001-04-31'",
        "k=date '2001-1-1'",
        "k=date '9999-12-31' + interval 1 day",
        "k=date '0001-01-01' - interval 1 day",
        "k=date '2001-01-01' + interval 1000000 year",
        "k=9",
        "k=a",
        "k=s",
        "b=s",
        "a=.",
        "a=.0.0",
        "a=.1234567890123456789",
    ]:
        bind(prefix + bad, calendar, ok=False)
    for too_deep in ("(" * 1025 + "b=1" + ")" * 1025, "not " * 1025 + "b=1"):
        bind(prefix + too_deep, calendar, ok=False, reason=6)
    bind("select " + "(" * 1025 + "a" + ")" * 1025 + " from v", calendar, ok=False, reason=6)
    bind("select " + "+".join(["a"] * 2049) + " from v", calendar)
    condition = " AND ".join(["b=1"] * 1024)
    bind(f"select case when {condition} then 1 else 0 end from v", calendar)
    assert words(bind(prefix + " and ".join(["b=1"] * 4097), calendar), 40, 1) == (4097,)
    for length in (8193, 32_740):
        q = prefix + "b in (" + ",".join(["1"] * length) + ")"
        assert words(bind(q, calendar), 1040, 1) == (length,)
        bind(q[:-1] + ",)", calendar, ok=False)
    # Force simultaneous extensions. The plan is over two MiB. The
    # missing comma on the last output is caught before any plan bytes.
    compact = schema("t", [("k", "int64")], 1)
    assert words(bind("select " + ",".join(["k"]*32750) + " from t", compact), 96, 1) == (32750*64,)
    bind("select " + ",".join(["k"]*32750) + " k k from t", compact, ok=False)
    for expr in [
        "sum(k)",
        "avg(k)",
        "a+k",
        "cast(k as int)",
        "cast(s as bigint)",
        "cast(a as decimal(19, 2))",
        "cast(a as decimal(3, 4))",
        "case when k is null then s else a end",
        "case when k is null then 1",
        "a*1.23456789012345678",
    ]:
        bind("select " + expr + " from v", calendar, ok=False)
    for cmp, code in zip(["<", "=", "<=", ">", "<>", ">=", "!="], [65, 66, 67, 68, 69, 70, 69]):
        plan = bind("SELECT revenue FROM sales WHERE revenue " + cmp + " +3")
        assert words(plan, 1032, 1) == (code,)
    for n in (16, 17, 63, 64):
        values = ",".join(f"'k{i}'" for i in range(n))
        plan = bind(f"select count(*) from sales where region in ({values})")
        assert len(routing(plan)[1]) == (16 if n == 16 else 0)
        assert words(plan, 1040, 1) == (n,)
    for keys, measures in [(8, 0), (7, 2), (5, 6), (4, 8), (1, 11), (0, 12),
                           (7, 3), (9, 0), (0, 13), (256, 0), (255, 1), (128, 128), (0, 256)]:
        columns = ",".join(["region"] * keys + ["count(*)"] * measures)
        by = ",".join(map(str, range(1, keys + 1)))
        sql = f"select {columns} from sales" + (f" group by {by}" if keys and measures else "")
        assert words(bind(sql), 96, 1) == (keys * 64 + measures * 32,)
    for leaves, literals in [(16, 64), (17, 64), (16, 65), (17, 65), (512, 2048)]:
        clause = " and ".join(["account=1"] * (leaves - 1))
        options = ",".join(["1"] * (literals - leaves + 1))
        plan = bind(f"select count(*) from sales where {clause} and account in ({options})")
        expect = 8192 + (leaves * 64 if leaves > 16 else 0) + (literals * 16 if literals > 64 else 0)
        assert len(plan) == expect
        for damaged in (plan[:-1], plan + b"x"):
            try:
                routing(damaged)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid plan accepted")
    for kind in ("double", "float", "bool", "binary", "valid:fixed16:fixed_size_binary[16]"):
        header = schema("t", [("k", "int32"), ("v", kind)], 1)
        good = bind("select count(v) from t where v is not null", header)
        assert routing(good) == ([2], [])
        assert words(good, 1032, 1) == (16,)
        missing = bind("select count(*) from t where v is null", header)
        assert words(missing, 1032, 1) == (14,)
        for sql in (
            "select v from t", "select v,count(*) from t group by v",
            "select min(v) from t", "select sum(v) from t", "select avg(v) from t",
            "select count(v+1) from t", "select count(k+v) from t",
            "select count(cast(v as int)) from t", "select count(*) from t where v=0",
            "select count(*) from t where k=v", "select count(*) from t where v=v",
            "select count(*) from t where v not in (1,2)", "select count(*) from t where starts_with(v,'a')",
        ):
            bind(sql, header, ok=False, reason=2 if "starts_with" in sql else 8)
    for bad in [
        "select sum(region) from sales",
        "select region from sales where revenue=18446744073709551616",
        "select revenue from sales where revenue = -9223372036854775809",
        "select revenue from sales where revenue = 9223372036854775808",
        "select revenue, count(*) from sales having 1 > 0",
        "select region from sales where region=3",
        "select count(*) from sales where contains(revenue,'5')",
        "select count(*) from others",
        "select count(*) from sales where region between 'a' and 'z' and account = 2; DROP",
        "select region as account from sales",
        "select a from sales",
        "select region+1 from sales",
        "select region, sum(revenue) from sales group by quantity",
        "select revenue, sum(revenue) from sales group by 1 having min(revenue)>1",
        "select revenue from sales order by 1 limit 0",
        "select revenue from sales order by 0 limit 10",
        "select revenue from sales order by 1 limit 9223372036854775808",
        "select revenue from sales limit 1.5",
        "select avg(*) from sales",
        "select from sales",
        "select count( from sales",
        "select a as x, b as x from sales",
        "select region as r, extra as r from sales",
        "select count(*) from sales where account in ()",
        "select count(*) from sales where region = '",
        "select count(*) from sales where " + " and ".join(["account=1"] * 17) + " and",
        "select region from sales where account in (" + ",".join(["1"] * 65) + ",)",
    ]:
        bind(bad, ok=False)
    for expanded in [
        "select " + ",".join(["region"] * 257) + " from sales",
        "select " + ",".join(["count(*)"] * 257) + " from sales",
        "select " + ",".join(["region"] * 7 + ["count(*)"] * 250) + " from sales group by 1,2,3,4,5,6,7",
    ]:
        assert sum(words(bind(expanded), 24, 2)) == 257
    longer = statement(SCHEMA, SALES.ljust(16384))
    invalid = longer[:4] + struct.pack("<I", 49153) + longer[8:]
    for raw in (bytes(4096), bytes(20479), bytes(20481), statement(SCHEMA, SALES)[:-1] + b"x",
                longer[:-1], longer + b"x", invalid):
        assert invoke(raw) == (2, b"")
        cases += 1
    print(f"native binder passed {cases} plan and rejection checks")


if __name__ == "__main__":

    def native(data):
        p = subprocess.run(
            [sys.argv[1]], input=data, stdout=subprocess.PIPE, timeout=3, check=False
        )
        return p.returncode, p.stdout

    suite(native)
