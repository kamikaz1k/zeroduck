COPY (SELECT * FROM (VALUES
  (120::BIGINT, 'CA', 1000::INTEGER),
  (99, 'US', 999),
  (NULL, 'CA', 1050),
  (-20, 'US', 1200),
  (80, 'CA', NULL)
) t(amount, region, customer_id))
TO 'examples/orders.parquet' (FORMAT PARQUET, COMPRESSION SNAPPY);
