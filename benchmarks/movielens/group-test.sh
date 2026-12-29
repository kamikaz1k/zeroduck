#!/bin/bash
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/{groups,bound} .
sha256sum groups bound
sha256sum --quiet -c inputs.sha256
echo 'name,wall_ns,user_us,system_us,peak_kib'
./meter g256-build taskset -c 0-3 bash /scripts/movielens/make-index.sh g256
./meter g256-fold taskset -c 0-3 bash /scripts/movielens/make-index.sh g256 fold
audit=/inputs/ml32/audit/g256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp g256.zdi "$tmp/actual.zdi"
(cd "$tmp" && sha256sum --quiet -c "$audit/index.sha256")
./probe g256.zdi <"$audit/frames" >"$tmp/actual.out"
(cd "$tmp" && sha256sum --quiet -c "$audit/probe.sha256")
echo "verified g256"
# Exercise per-occurrence mask alignment, multiworker handoff, and failures.
q='SELECT count(*),sum(rating_x2) FROM t;'
part=u32/000.parquet
for mask in '101,' '11111110' '000000001,' '00000#00,' '10101010,0,' '00000000,,' ',';do
  s=0
  ./groups --sql "$q" "$mask" '' "$part" >"$tmp/bad" || s=$?
  [[ $s == 2 && ! -s "$tmp/bad" ]]
done
for cpus in 0 0-3 0-7; do
  for trial in {1..12}; do
    a=$(taskset -c "$cpus" ./groups --sql "$q" '10101010,01010101,00000000,' '' "$part" "$part" "$part")
    [[ $a == '1000008,7131641' ]]
    b=$(taskset -c "$cpus" ./groups --sql "$q" '10000000,00000001,' '' "$part" "$part")
    [[ $b == '250002,1759680' ]]
  done
done
echo "verified group transport"
source /inputs/ml32/snapshot.sh
cp /inputs/ml32/grouped .
sha256sum grouped
for layout in u1 u32 u128;do
  n=${layout:1}
  sizes=()
  for ((i=0;i<n;i++));do sizes+=("$((256/n))");done
  attach_spans g256.zdi "${sizes[@]}" >"$layout.zdi.zdg.pending"
  mv "$layout.zdi.zdg.pending" "$layout.zdi.zdg"
  sha256sum --quiet -c "$audit/$layout.sha256"
done
echo "verified group spans"
