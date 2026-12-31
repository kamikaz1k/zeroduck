"""Native SQL binding, including type and cardinality failures before data I/O."""

import struct
import subprocess
import sys

from qa_wire import routing, schema, statement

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

    def bind(sql, header=SCHEMA, ok=True):
        nonlocal cases
        rc, plan = invoke(statement(header, sql))
        assert rc == (0 if ok else 2) and len(plan) == (8192 if ok else 0), (
            sql[:200],
            rc,
            len(plan),
        )
        cases += 1
        return plan

    def words(plan, offset=0, n=8):
        return struct.unpack_from(f"<{n}q", plan, offset)

    plan = bind(SALES)
    assert words(plan, 0, 16) == (6, 1, 30, 2, 2, 2, 68, 2, 10000, 3, 1, 20, 192, 0, 2, 3)
    assert routing(plan) == ([1, 2, 3, 4], [2710, 2718])
    assert words(plan, 384) == (3, 0, 0, 0, 22, 128, 1, 0)
    assert words(plan, 448) == (4, 0, 0, 0, 25, 160, 2, 0)
    assert words(plan, 1024) == (1, 17, 2, 0, 0, 0, 0, 0)
    assert words(plan, 1088) == (3, 68, 1, 2, 0, 0, 0, 0)
    assert words(plan, 2048, 6) == (3072, 2, 3075, 2, 100, 0)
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
    for cmp, code in zip(["<", "=", "<=", ">", "<>", ">=", "!="], [65, 66, 67, 68, 69, 70, 69]):
        plan = bind("SELECT revenue FROM sales WHERE revenue " + cmp + " +3")
        assert words(plan, 1032, 1) == (code,)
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
        "select revenue from sales order by 1 limit 4097",
        "select revenue from sales limit 1.5",
        "select avg(*) from sales",
        "select from sales",
        "select count( from sales",
        "select a as x, b as x from sales",
        "select region as r, extra as r from sales",
        "select count(*) from sales where account in ()",
        "select count(*) from sales where region = '",
        "select count(*) from sales where region = '" + "A" * 5120 + "'",
        "select count(*) from sales where " + " and ".join(["account=1"] * 17),
        "select region from sales where account in (" + ",".join(["1"] * 17) + ")",
        "select " + ",".join(["region"] * 5) + " from sales",
        "select " + ",".join(["count(*)"] * 9) + " from sales",
    ]:
        bind(bad, ok=False)
    for raw in (bytes(4096), bytes(20479), bytes(20481), statement(SCHEMA, SALES)[:-1] + b"x"):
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
