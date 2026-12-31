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

    @property
    def sql(self):
        return (
            f"SELECT {self.projection} FROM {self.table} WHERE {self.where} "
            f"{self.grouped} {self.final}"
        ).strip()

    def map_sql(self, relation):
        return f"SELECT {self.partial} FROM {relation} WHERE {self.where} {self.grouped}"

    @property
    def merge_sql(self):
        kinds = {"s": "VARCHAR", "i": "BIGINT", "h": "HUGEINT"}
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
        REGIONS + " AND starts_with(extra,'k/') AND contains(extra,'et') AND quantity IS NOT NULL",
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
