#!/bin/bash
# The low index and the quotient can collide independently. Never equate partial keys.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R /inputs/quotient "$tmp/data"
(cd "$tmp/data" && sha256sum -c --quiet /inputs/quotient.sha256)
readers=(v47 quotient-{wide,small,spread,fallback})
for exe in "${readers[@]}" quotient-{hit,second,spill,used}; do
  cp /binset/"$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb
run() {
  local exe=$1 expected=$2 code=0
  timeout 45 "$tmp/$exe" k "$op" : % "$sched@" "${files[@]}" >"$tmp/out" || code=$?
  if [[ $expected == reject ]];then
    [[ $code == 2 && ! -s "$tmp/out" ]] && return 0
  elif [[ $code == 0 ]] && cmp -s "$tmp/answer" "$tmp/out";then return 0
  fi
  echo "unexpected $label $op $sched $exe status $code, expected $expected"
  head -2 "$tmp/out"
  exit 1
}
while read -r label all nonempty <&3; do
  files=("$tmp/data/$label-"*.parquet)
  [[ ${#files[@]} == 8 ]]
  for op in ne starts_with; do
    where='k IS NOT NULL';n=$all
    if [[ $op == ne ]];then where="k<>''::BLOB";n=$nonempty;fi
    ./duckdb -batch -bail -noheader -csv -c "SET threads=8; SELECT count(DISTINCT k)
      FROM read_parquet('$tmp/data/$label-*.parquet') WHERE $where" >"$tmp/answer"
    [[ $(cat "$tmp/answer") == "$n" ]]
    for sched in '' + '^';do
      for exe in "${readers[@]}";do
        for ((i=1;i<=${REPEATS:-2};++i));do run "$exe" "$n";done
      done
      if [[ -n $sched ]];then
        run quotient-hit reject
        if [[ $label == last22x* ]];then
          if ((n>4));then run quotient-second reject;else run quotient-second "$n";fi
          if ((n>132));then run quotient-spill reject;else run quotient-spill "$n";fi
        fi
        if [[ $label == dict ]];then run quotient-used reject;fi
      fi
    done
    echo "$label $op $n matched in serial, file and row-group modes including forced fallback"
  done
done 3<"$tmp/data/counts"
