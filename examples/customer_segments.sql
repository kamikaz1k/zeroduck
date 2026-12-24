-- Customer 1000 belongs to two segments. NULL keys do not match.
COPY (SELECT * FROM (VALUES
  (999::INTEGER, 20::INTEGER),
  (1000, 10),
  (1000, 20),
  (1050, 30),
  (1200, 10),
  (1500, 40),
  (NULL, 50)
) d(customer_id, segment_id))
TO 'examples/customer_segments.parquet' (FORMAT PARQUET, COMPRESSION SNAPPY);
