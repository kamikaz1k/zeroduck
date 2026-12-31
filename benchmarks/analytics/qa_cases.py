"""Fixed distributed controls. Each unmodified SQL statement is also
executed independently by DuckDB over all of the original Parquet files.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    table: str
    projection: str
    where: str
    grouped: str
    final: str
    partial: str
    types: str
    merge: str
    retire: str
    original: str = ""

    @property
    def sql(self):
        if self.original:
            return self.original
        return (
            f"SELECT {self.projection} FROM {self.table} WHERE {self.where} "
            f"{self.grouped} {self.final}"
        ).strip()

    def map_sql(self, relation):
        return f"SELECT {self.partial} FROM {relation} WHERE {self.where} {self.grouped}"

    @property
    def merge_sql(self):
        kinds = {
            "s": "VARCHAR",
            "i": "BIGINT",
            "h": "HUGEINT",
            "d": "DECIMAL(38,2)",
            "f": "DECIMAL(38,4)",
            "g": "DECIMAL(38,6)",
        }
        fields = ",".join(f"'v{i}':'{kinds[c]}'" for i, c in enumerate(self.types))
        read = (
            "read_csv('/dev/stdin',header=false,auto_detect=false,parallel=false,"
            "delim=',',nullstr='__NULL__',columns={" + fields + "})"
        )
        return f"SELECT {self.merge} FROM {read} {self.grouped} {self.retire}"


REGIONS = "region IN ('US','UK')"
REVENUE = REGIONS + " AND revenue > 100"
GROUP = "GROUP BY 1"
PAIR = "GROUP BY 1,2"
CASES = {
    "sales": Case(
        "sales",
        "region,product_category,SUM(revenue),AVG(quantity)",
        REVENUE,
        PAIR,
        "HAVING SUM(revenue)>10000 ORDER BY SUM(revenue) DESC,1,2 LIMIT 20",
        "region,product_category,sum(revenue),sum(quantity),count(quantity)",
        "sshhi",
        "v0,v1,sum(v2),sum(v3)/nullif(sum(v4),0)",
        "HAVING sum(v2)>10000 ORDER BY 3 DESC,1,2 LIMIT 20",
    ),
    "measures": Case(
        "sales",
        "region,product_category,count(*),count(quantity),sum(revenue),"
        "sum(quantity*revenue),min(quantity),max(quantity),avg(quantity),avg(revenue)",
        REGIONS,
        PAIR,
        "",
        "region,product_category,count(*),count(quantity),sum(revenue),"
        "sum(quantity*revenue),min(quantity),max(quantity),sum(quantity),count(revenue)",
        "ssiihhiihi",
        "v0,v1,sum(v2),sum(v3),sum(v4),sum(v5),min(v6),max(v7),"
        "sum(v8)/nullif(sum(v3),0),sum(v4)/nullif(sum(v9),0)",
        "",
    ),
    "text": Case(
        "sales",
        "product_category,count(*),sum(revenue*quantity)",
        REGIONS
        + " AND starts_with(extra,'k/') AND contains(extra,'et') AND quantity IS NOT NULL",
        GROUP,
        "",
        "product_category,count(*),sum(revenue*quantity)",
        "sih",
        "v0,sum(v1),sum(v2)",
        "",
    ),
    "summary": Case(
        "sales",
        "count(*),sum(revenue*quantity),avg(quantity),min(revenue),max(revenue)",
        REVENUE,
        "",
        "",
        "count(*),sum(revenue*quantity),sum(quantity),count(quantity),min(revenue),max(revenue)",
        "ihhiii",
        "coalesce(sum(v0),0),sum(v1),sum(v2)/nullif(sum(v3),0),min(v4),max(v5)",
        "",
    ),
    "accounts": Case(
        "sales",
        "account,count(*),sum(revenue),avg(quantity)",
        REVENUE,
        GROUP,
        "HAVING sum(revenue)>100 ORDER BY sum(revenue) DESC,1 LIMIT 25",
        "account,count(*),sum(revenue),sum(quantity),count(quantity)",
        "iihhi",
        "v0,sum(v1),sum(v2),sum(v3)/nullif(sum(v4),0)",
        "HAVING sum(v2)>100 ORDER BY 3 DESC,1 LIMIT 25",
    ),
    "rows": Case(
        "sales",
        "row_id,region,revenue*quantity",
        REGIONS + " AND quantity BETWEEN 0 AND 12",
        "",
        "ORDER BY 1 LIMIT 50",
        "row_id,region,revenue*quantity",
        "isi",
        "v0,v1,v2",
        "ORDER BY 1 LIMIT 50",
    ),
    "missing": Case(
        "sales",
        "count(*),sum(revenue)",
        "region='absent'",
        "",
        "",
        "count(*),sum(revenue)",
        "ih",
        "coalesce(sum(v0),0),sum(v1)",
        "",
    ),
    # First two IDs in numeric order seen in exactly two physical files
    # of the four-file sample. Chosen by coverage before timing.
    "features": Case(
        "census",
        "feature_id,count(*),sum(value_count),avg(value_count),max(value_count)",
        "feature_id IN (87,115) AND value_count>=1",
        GROUP,
        "",
        "feature_id,count(*),sum(value_count),count(value_count),max(value_count)",
        "iihii",
        "v0,sum(v1),sum(v2),sum(v2)/nullif(sum(v3),0),max(v4)",
        "",
    ),
    "cells": Case(
        "census",
        "cell_id,count(*),sum(value_count),avg(value_count)",
        "feature_id IN (1805,16383) AND value_count>=1",
        GROUP,
        "HAVING sum(value_count)>=2 ORDER BY sum(value_count) DESC,1 LIMIT 20",
        "cell_id,count(*),sum(value_count),count(value_count)",
        "iihi",
        "v0,sum(v1),sum(v2),sum(v2)/nullif(sum(v3),0)",
        "HAVING sum(v2)>=2 ORDER BY 3 DESC,1 LIMIT 20",
    ),
}

# Keep the exact original SQL distinct from the distributed DuckDB control
# decomposition. Preparation compares these bytes to tpch_queries().
Q12 = """SELECT
    l_shipmode,
    sum(
        CASE WHEN o_orderpriority = '1-URGENT'
            OR o_orderpriority = '2-HIGH' THEN
            1
        ELSE
            0
        END) AS high_line_count,
    sum(
        CASE WHEN o_orderpriority <> '1-URGENT'
            AND o_orderpriority <> '2-HIGH' THEN
            1
        ELSE
            0
        END) AS low_line_count
FROM
    orders,
    lineitem
WHERE
    o_orderkey = l_orderkey
    AND l_shipmode IN ('MAIL', 'SHIP')
    AND l_commitdate < l_receiptdate
    AND l_shipdate < l_commitdate
    AND l_receiptdate >= CAST('1994-01-01' AS date)
    AND l_receiptdate < CAST('1995-01-01' AS date)
GROUP BY
    l_shipmode
ORDER BY
    l_shipmode;
"""
Q6 = """SELECT
    sum(l_extendedprice * l_discount) AS revenue
FROM
    lineitem
WHERE
    l_shipdate >= CAST('1994-01-01' AS date)
    AND l_shipdate < CAST('1995-01-01' AS date)
    AND l_discount BETWEEN 0.05
    AND 0.07
    AND l_quantity < 24;
"""
Q1 = """SELECT
    l_returnflag,
    l_linestatus,
    sum(l_quantity) AS sum_qty,
    sum(l_extendedprice) AS sum_base_price,
    sum(l_extendedprice * (1 - l_discount)) AS sum_disc_price,
    sum(l_extendedprice * (1 - l_discount) * (1 + l_tax)) AS sum_charge,
    avg(l_quantity) AS avg_qty,
    avg(l_extendedprice) AS avg_price,
    avg(l_discount) AS avg_disc,
    count(*) AS count_order
FROM
    lineitem
WHERE
    l_shipdate <= CAST('1998-09-02' AS date)
GROUP BY
    l_returnflag,
    l_linestatus
ORDER BY
    l_returnflag,
    l_linestatus;
"""

REVENUE_DECIMAL = "sum(l_extendedprice * l_discount)"
PRICE = "l_extendedprice * (1 - l_discount)"
SHIP = "l_commitdate < l_receiptdate AND l_shipdate < l_commitdate"
SHIP_COUNT = (
    "l_shipmode, count(*), "
    "sum(CASE WHEN " + SHIP + " THEN 1 ELSE 0 END), "
    "sum(CASE WHEN NOT (" + SHIP + ") THEN l_extendedprice ELSE 0 END)"
)


def revenue_case(where, original=""):
    return Case(
        "lineitem",
        REVENUE_DECIMAL + " AS revenue",
        where,
        "",
        "",
        REVENUE_DECIMAL,
        "f",
        "sum(v0)",
        "",
        original,
    )


LINEITEM = {
    "q6": revenue_case(
        "l_shipdate >= CAST('1994-01-01' AS date) AND l_shipdate < CAST('1995-01-01' AS date) "
        "AND l_discount BETWEEN 0.05 AND 0.07 AND l_quantity < 24",
        Q6,
    ),
    "q1": Case(
        "lineitem",
        "",
        "l_shipdate <= CAST('1998-09-02' AS date)",
        PAIR,
        "",
        f"l_returnflag, l_linestatus, sum(l_quantity), sum(l_extendedprice), sum({PRICE}), "
        f"sum({PRICE} * (1 + l_tax)), sum(l_discount), count(l_quantity), "
        "count(l_extendedprice), count(l_discount), count(*)",
        "ssddfgdiiii",
        "v0, v1, sum(v2), sum(v3), sum(v4), sum(v5), sum(v2)/nullif(sum(v7),0), "
        "sum(v3)/nullif(sum(v8),0), sum(v6)/nullif(sum(v9),0), sum(v10)",
        "ORDER BY 1,2",
        Q1,
    ),
    "bounds": revenue_case(
        "l_shipdate >= DATE '1996-01-01' AND "
        "l_shipdate < DATE '1996-01-01' + INTERVAL '1' YEAR AND "
        "l_discount BETWEEN (0.03 - 0.01) AND (0.03 + 0.01) AND l_quantity < 25"
    ),
    "shipping": Case(
        "lineitem",
        SHIP_COUNT,
        "l_shipdate BETWEEN DATE '1994-01-01' AND DATE '1994-12-31' "
        "AND (l_shipmode IN ('MAIL','SHIP') OR (l_discount > .07 AND l_tax <= .04))",
        GROUP,
        "ORDER BY 1",
        SHIP_COUNT,
        "sihd",
        "v0, sum(v1), sum(v2), sum(v3)",
        "ORDER BY 1",
    ),
    "one_day": revenue_case(
        "l_shipdate = DATE '1996-02-29' AND l_discount BETWEEN .05 AND .07 AND l_quantity < 24"
    ),
}
ALL_CASES = {**CASES, **LINEITEM}

# Two-pin SF1 benchmark, including the single-table controls.
LOCAL_QUERIES = {
    "q1": Q1,
    "q6": Q6,
    "q12": Q12,
    "alternate": Q12.replace("'MAIL', 'SHIP'", "'AIR', 'RAIL', 'TRUCK'")
    .replace("1994-", "1996-")
    .replace("1995-", "1997-"),
    "all": (
        "SELECT o_orderpriority, COUNT(*), SUM(l_quantity) FROM lineitem "
        "INNER JOIN orders ON l_orderkey=o_orderkey GROUP BY 1 ORDER BY 1"
    ),
}
