#!/bin/bash
# End-to-end administrative smoke tests on nullable synthetic files only.
set -euo pipefail
cd /tmp/ml32
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
cp /inputs/ml32/{catalog.sh,snapshot.sh,fine.sh,bound,fold,probe,capped,cut,paged,pbuild,one,cut-one} .
cp /inputs/ml32/segments extract
cp -r /inputs/ml32/replay .
printf '%s' "$(cat replay/second.list)" >trailing
cp replay/second.list.spans trailing.spans
q='select count(*),sum(rating_x2) from t where movie_id=7'
q2='select count(*),sum(rating_x2) from t where movie_id in (7,-8)'
q3='select count(*),sum(rating_x2) from t where movie_id is null'
# Paths containing any whitespace are outside the supported grammar.
for spacing in ' ' '   ' $'\t';do
  sed "s/  /$spacing/" trailing >bad-rows
  if bash catalog.sh query bad-rows invalid movie_id "$q" >out 2>err;then exit 2;fi
  [[ ! -s out ]]
done
printf 'verified manifest separators\n'
for kind in files groups pages;do
  export INDEX_KIND=$kind
  run(){ bash catalog.sh "$1" "$2" "$kind" movie_id "${@:3}"; }
  # Complete last records must be honored with or without a final newline.
  run refresh replay/first.list
  [[ $(run query replay/first.list "$q" 2>err) == '0,NULL' && ! -s err ]]
  [[ $(run query trailing "$q" 2>err) == '2,12' && -s err ]]
  old=$(cat "$kind/current")
  INTERRUPT_BEFORE_PUBLISH=1 run refresh trailing && exit 2 || [[ $? == 3 ]]
  [[ $old == "$(cat "$kind/current")" ]]
  run refresh trailing
  answer=$(printf '%s\n%s\n%s' "$q" "$q2" "$q3"|run query trailing 2>err)
  [[ $answer == $'2,12\n4,16\n6,12' && ! -s err ]] || { echo "$kind $answer";exit 2; }
  new=$(cat "$kind/current")
  [[ $new != "$old" ]]
  if [[ $kind != files ]];then
    printf '2\n2\n1\n3\n' >trailing.spans
    if run refresh trailing >out 2>err;then exit 2;fi
    [[ "$(cat "$kind/current")" == "$new" ]]
    cp replay/second.list.spans trailing.spans
  fi
  # Damage an active partial. Refresh repairs it before publishing.
  hash=$(head -c64 trailing)
  if [[ $kind == files ]];then part=$kind/partial/movie_id/binary/$hash
  else part=$kind/partial/movie_id/$kind/$hash.2/000.keys;fi
  [[ -f $part ]]
  printf 'damage' >"$part"
  run refresh trailing 2>err
  grep -q 'new=1 files=4' err
  [[ $new == "$(cat "$kind/current")" ]]
  printf 'invalid' >"$kind/objects/$new/index"
  [[ $(run query trailing "$q" 2>err) == '2,12' && -s err ]]
  echo "verified $kind CLI"
done
printf 'unadmitted' >replay/b.parquet
if run query trailing "$q" >out 2>err;then exit 2;fi
[[ ! -s out ]]
echo "verified identity rejection"
