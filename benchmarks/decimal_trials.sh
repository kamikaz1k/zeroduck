# Original TPC-H numeric types, mixed and manually rescaled control.
threads=1
mode=@
for shape in original measure integer; do
  name=tpch-slice-$shape
  file=decimal/$shape.parquet
  args=(q ge 25 price @ "$file")
  sql="SELECT count(*),sum(price),count(price),min(price),max(price),sum(price)::VARCHAR||'/'||count(price)::VARCHAR FROM read_parquet('$file') WHERE q>=25;"
  timed_pair
done
