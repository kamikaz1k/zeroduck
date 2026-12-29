#!/bin/bash
# Offline cost experiment. Reuse the trusted GROUP BY reader at eight
# page-start buckets per group. Check the entire index, including offsets.
set -euo pipefail
export LC_ALL=C
cd /tmp/ml32
if [[ ${1-} == extract ]];then
  mkdir -p page-parts
  next=0
  for part in u32/*.parquet;do
    for ((i=0;i<8;i++));do
      printf -v dest 'page-parts/%03d.keys' "$next"
      printf -v selector '%08d,' $((10**i))
      for b in {0..7};do
        if [[ ${ONE_WRITER:-0} == 1 ]];then
          ./cut-one --sql 'SELECT movie_id,count(*) FROM t GROUP BY movie_id;' "$selector" "$b" "$part"
        else
          ./cut --sql 'SELECT movie_id,count(*) FROM t GROUP BY movie_id;' "$selector" "$b" "$part" >page-parts/scratch
          if [[ -s page-parts/scratch ]];then cat page-parts/scratch
          else printf '\004\000\000\000';fi
        fi
      done >"$dest.pending"
      mv "$dest.pending" "$dest"
      ((++next))
    done
  done
  [[ $next == 256 ]]
  exit 0
fi
cp /inputs/ml32/{cut,cut-one,pbuild} .
audit=/inputs/ml32/audit/g256
if [[ ${1-} != fold ]];then
  grep '  u32/' inputs.sha256 | sha256sum --quiet -c -
  ./meter extract taskset -c 0-3 bash /scripts/movielens/page-test.sh extract
fi
./meter fold taskset -c 0-3 bash -ec './pbuild page-parts/*.keys >postings.zdp'
sha256sum --quiet -c "$audit/postings.sha256"
source /inputs/ml32/snapshot.sh
sizes=()
for ((i=0;i<32;i++));do sizes+=(8);done
attach_spans postings.zdp "${sizes[@]}" >u32.zdi.zdp.pending
mv u32.zdi.zdp.pending u32.zdi.zdp
sha256sum --quiet -c "$audit/u32.page.sha256"
wc -c u32.zdi.zdp page-parts/*.keys | sed -n '1p;$p'
echo "verified page catalog"
