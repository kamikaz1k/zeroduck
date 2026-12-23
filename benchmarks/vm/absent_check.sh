#!/bin/bash
# Verify all results, observable vector entry, complete skipped batches and both tails.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/absent/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/absent.sha256)
for exe in v47 absent-{eight,lanes,read,both}; do cp /binset/"$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp"/{v47,absent-*}
run() {
  local reader=$1 expected=$2 status=0
  echo "$name $sched$mode $reader $expected" >&2
  timeout 25 "$tmp/$reader" --by s s ne : n "$sched$mode" "$file" >"$tmp/out" || status=$?
  if ((expected==1)); then
    [[ $status == 2 && ! -s "$tmp/out" ]] || {
      echo "expected empty refusal, got $status" >&2
      exit 1
    }
  else
    [[ $status == 0 ]]
    sort "$tmp/out" | cmp - "$tmp/duck"
  fi
}
tested=0
while read -r name wide full card freq <&3;do
  file="$tmp/$name.parquet"
  from="FROM read_parquet('$file') WHERE s<>''::BLOB"
  for mode in '#c64' '#d';do
    if [[ $mode == '#d' ]];then
      sql="SELECT '0x'||hex(s),count(DISTINCT n) $from GROUP BY s"
      want=$card
    else
      sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) $from GROUP BY s,n"
      want=$freq
    fi
    ./duckdb -batch -bail -noheader -csv -c "SET threads=8; $sql" | sort >"$tmp/duck"
    [[ $(sha256sum <"$tmp/duck" | cut -c1-64) == "$want" ]]
    for sched in '' + '^';do
      for exe in v47 absent-eight absent-lanes;do run "$exe" 0;done
      if ((wide>=0)) && [[ -n $sched ]];then
        run absent-read "$wide"
        run absent-both "$full"
      fi
    done
    echo "$name $mode $want matched on all three schedules"
    ((++tested))
  done
done 3<"$tmp/expected"
[[ $tested == 112 ]]
echo "$tested ranked and grouped outputs checked with lane and tail detectors"
