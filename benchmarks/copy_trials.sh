# Holdouts for the two-width Snappy copy experiment.
reader=/bench/snappy-copy
sha256sum "$reader" >&2
if [[ ${STAGE:-0} == 1 ]]; then
  mkdir /tmp/sf10
  cp -R yellow_narrow hits_narrow projected-snappy /tmp/
  cp -R sf10/balanced /tmp/sf10/
  cd /tmp
fi
threads=8
mode='+@'
measure() {
  local name=$1 k=$2 limit=$3 m=$4
  shift 4
  printf -v files "'%s'," "$@"
  args=("$k" lt "$limit" "$m" "$mode" "$@")
  sql="SELECT count(*),sum($m),count($m),min($m),max($m),sum($m)::VARCHAR||'/'||count($m)::VARCHAR FROM read_parquet([${files%,}]) WHERE $k<$limit;"
  timed_pair
}
measure yellow PULocationID 100 cents yellow_narrow/*.parquet
if [[ ${TAXI_ONLY:-0} == 1 ]]; then return; fi
measure regions RegionID 100 width_px hits_narrow/*.parquet
measure lineitem quantity 25 cents sf10/balanced/*.parquet
paths=(projected-snappy/[0-7].parquet)
printf -v files "'%s'," "${paths[@]}"
for key in Title URL MobilePhoneModel; do
  name=$key
  args=("$key" ne : '*' "$mode" "${paths[@]}")
  sql="SELECT count(*) FROM read_parquet([${files%,}]) WHERE $key<>'';"
  timed_pair
done
