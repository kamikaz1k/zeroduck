#!/bin/bash
# Stress verification, never mixed into performance results.
set -euo pipefail
cd /tmp/ml32
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp zero "$tmp/"
cd "$tmp"
cp /inputs/ml32/{catalog.sh,snapshot.sh,fine.sh,bound,fold,probe,capped,cut,paged,pbuild,one,cut-one} .
cp /inputs/ml32/segments extract
cp -r /inputs/ml32/synthetic .
cp /inputs/ml32/keys keybuild
i=0
for file in synthetic/f{0..5}.parquet synthetic/null.parquet;do
  ./keybuild --sql 'SELECT movie_id,count(*) FROM t GROUP BY movie_id;' '' '' "$file" >"k$i"
  ((++i))
done
sha256sum --quiet -c synthetic/sorted.sha256
source snapshot.sh
manifest=synthetic/sample.list
inspect_snapshot "$manifest"
gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/movielens/runner.c -o test
awk -F '\t' '{print "SELECT count(*),sum(rating_x2) FROM t WHERE "$4";"}' synthetic/cases.tsv >sql
for kind in files groups pages;do
  export INDEX_KIND=$kind
  bash catalog.sh refresh "$manifest" "$kind" movie_id
  if [[ $kind == files ]];then
    pin "$kind" movie_id
    [[ $ordered == 1 ]]
    taskset -c 0-3 ./test synthetic/cases.tsv "$catalog" 4 1 0 warm sum 123 "${live[@]}"
  fi
  echo "reader $kind"
  taskset -c 0-3 bash catalog.sh query "$manifest" "$kind" movie_id <sql
done
