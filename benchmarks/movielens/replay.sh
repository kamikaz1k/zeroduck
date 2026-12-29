#!/bin/bash
# Run after staging the inputs and the two packed tools. Outputs on stdout
# contain only replay observations. The host separately compares CSV oracles.
set -euo pipefail
cd /tmp/ml32
source /inputs/ml32/snapshot.sh
cp /inputs/ml32/segments extract
cp /inputs/ml32/{fold,bound} .
cp -r /inputs/ml32/replay .
gcc -std=c11 -O2 -Wall -Wextra -Werror -DREPLAY /scripts/movielens/runner.c -o replay-driver
state=$(mktemp -d)
trap 'rm -rf "$state"' EXIT
run(){
  local name=$1 snapshot=$2 sql=$3 dir=$4 column=${5:-movie_id}
  inspect_snapshot "replay/$snapshot.list"
  pin "$dir" "$column"
  printf '%s\n' "${slots[@]}" >ordinals
  local path=$catalog uncovered=0
  for i in "${slots[@]}";do if [[ $i == -1 ]];then ((++uncovered));fi;done
  if [[ $path == - ]]; then
    # A rejected catalog means full scans. Do not probe the invalid data.
    awk -F "\t" 'BEGIN{OFS="\t"}{$3="-";print}' "replay/$sql.tsv" >"$state/bypass.tsv"
    sqlfile=$state/bypass.tsv
    path=u32.zdi  # reader starts, but receives no keys
  else sqlfile=replay/$sql.tsv; fi
  echo "case $name $snapshot $uncovered ${#live[@]}"
  if [[ ${TIMINGS_ONLY:-0} == 0 && ${NATIVE_CHECK:-1} == 1 ]]; then
    while IFS=$'\t' read -r q family keys pred; do
      where=""
      if [[ $pred != - ]];then where=" WHERE $pred";fi
      answer=$(taskset -c 0-3 ./bound --sql "SELECT count(*),sum(rating_x2) FROM t$where;" "$(locator "$column")" '' "${live[@]}")
      echo "native $q $answer"
    done <"replay/$sql.tsv"
  fi
  if [[ ${TIMINGS_ONLY:-0} == 1 ]]; then return; fi
  taskset -c 0-3 ./replay-driver "$sqlfile" "$path" 4 "${PASSES:-4}" 0 warm sum 51 "${live[@]}"
}
publish(){
  local tag=$1 snap=$2 dir=$3
  inspect_snapshot "replay/$snap.list"
  # Include cached-segment validation, grouping, fold and publication. File
  # identity checks belong to snapshot admission, as for the scan control.
  ./meter "$tag" taskset -c 0-3 bash -ec '
    source /inputs/ml32/snapshot.sh
    mapfile -t ids < <(cut -d" " -f1 "$1")
    mapfile -t live < <(cut -d" " -f3 "$1")
    refresh "$2" movie_id
  ' replay "replay/$snap.list" "$dir"
}
a=$state/every
d=$state/batch
./meter admit taskset -c 0-3 bash -ec 'source /inputs/ml32/snapshot.sh; inspect_snapshot replay/initial.list'
publish initial initial "$a"
./meter pin taskset -c 0-3 bash -ec 'source /inputs/ml32/snapshot.sh; mapfile -t ids < <(cut -c1-64 replay/initial.list); pin "$1" movie_id; [[ $catalog != - && $ordered == 1 ]]' pin "$a"
cp -r "$a" "$d"
du -sb "$a" "$a/partial" "$a/objects" >&2
run base initial daily "$a"
run pending append daily "$a"
before=$(cat "$a/current")
INTERRUPT_BEFORE_PUBLISH=1 refresh "$a" movie_id && exit 1 || [[ $? == 3 ]]
[[ "$before" == "$(cat "$a/current")" ]]
run interrupted append daily "$a"
# Fault injection populated the partial cache. Restore the original baseline
# from the independent daily copy before measuring per-event refresh.
a=$state/clean
cp -r "$d" "$a"
publish append append "$a"
run appended append daily "$a"
run compacting compact daily "$a"
publish compact compact "$a"
run compacted compact daily "$a"
run deleting drop daily "$a"
publish drop drop "$a"
run dropped drop daily "$a"
run stale drop daily "$d"
publish batch drop "$d"
cmp "$a/current" "$d/current"
run daily drop daily "$d"
run duplicates reorder daily "$d"
if [[ ${TIMINGS_ONLY:-0} == 1 ]];then echo complete;exit;fi
# Small independent fixtures include all-NULL keys, null-only measures,
# and replacement with two occurrences of the same immutable file.
b=$state/nullable
run unindexed first nulls "$b"
publish nulls first "$b"
run nullable first nulls "$b"
run changed second nulls "$b"
publish replace second "$b"
run updated second nulls "$b"
run wrongColumn second nulls "$b" other
ptr=$(cat "$b/current")
mv "$b/objects/$ptr/index" "$state/saved"
run missing second nulls "$b"
printf broken >"$b/objects/$ptr/index"
run corrupt second nulls "$b"
mv "$state/saved" "$b/objects/$ptr/index"
printf broken >"$b/objects/$ptr/metadata"
run badmeta second nulls "$b"
printf bad >"$b/current"
run badpointer second nulls "$b"
echo complete
