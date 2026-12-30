-- DuckDB 2.0.1 with its matching tpch extension. Run in a new :memory: database.
-- A single child of SF 100000, approximately 6 million LINEITEM rows.
SET threads = 1;
LOAD tpch;
CALL dbgen(sf=100000, children=100000, step=97111);
SELECT count(*) AS lines,
       count(*) FILTER (WHERE l_partkey NOT BETWEEN 1 AND 20000000000) AS invalid_part_ids,
       count(*) FILTER (WHERE l_suppkey NOT BETWEEN 1 AND 1000000000) AS invalid_supplier_ids
FROM lineitem;
