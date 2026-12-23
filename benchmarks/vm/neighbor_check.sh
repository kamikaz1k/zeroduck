#!/bin/bash
# Check local equality, active queue boundaries and the exact number of copies.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/neighbor/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/neighbor.sha256)
readers=(v47 neighbor-{set,all,wide,split} "$@")
for exe in "${readers[@]}" neighbor-{hit,long,wrong,cell}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; wrong=0
run_neighbor() {
  local exe=$1
  shift
  status=0
  timeout 40 "$tmp/$exe" "$@" >"$tmp/out" || status=$?
}
assert_stop() {
  if [[ $status != 2 || -s $tmp/out ]]; then
    echo "$name $1 unexpected status or output ($status)" >&2
    exit 1
  fi
  stops=$((stops+1))
}
while read -r name kind count include_empty digest <&3; do
  file="$tmp/$name.parquet"
  from="FROM read_parquet('$file') WHERE k<>''::BLOB"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(k),count(*) n $from GROUP BY k ORDER BY n DESC;" >"$tmp/oracle"
  ./duckdb -batch -bail -csv -noheader -c "SELECT count(DISTINCT k) $from;" >"$tmp/scalar"
  [[ $(sort "$tmp/oracle" | sha256sum | cut -d' ' -f1) == "$digest" && $(cat "$tmp/scalar") == "$count" ]]
  for exe in "${readers[@]}"; do
    for sched in '' + '^'; do
      echo "$name $exe $sched" >&2
      run_neighbor "$exe" k ne : % "$sched@" "$file"
      [[ $status == 0 ]]
      cmp "$tmp/scalar" "$tmp/out"
      run_neighbor "$exe" k starts_with : % "$sched@" "$file"
      [[ $status == 0 && $(cat "$tmp/out") == "$include_empty" ]]
      for limit in '' 7; do
        run_neighbor "$exe" --by k k ne : '*' "$sched#$limit" "$file"
        [[ $status == 0 ]]
        if ((count)); then
          awk -v k="${limit:-$count}" -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
        else
          [[ ! -s $tmp/out ]]
        fi
      done
      ok=$((ok+4))
    done
  done
  # The first equal item after a full drain cannot see the old pointer.
  for exe in neighbor-hit neighbor-long; do
    run_neighbor "$exe" k ne : % @ "$file"
    case "$kind/$exe" in
      short/neighbor-long|queue16/*|different/*|empty/*)
        [[ $status == 0 ]]
        cmp "$tmp/scalar" "$tmp/out"
        ok=$((ok+1));;
      *) assert_stop "$exe";;
    esac
  done
  if [[ $kind == cache ]]; then
    run_neighbor neighbor-cell --by k k ne : '*' '#' "$file"
    assert_stop neighbor-cell
  elif [[ $kind == different ]]; then
    # Omitting the mismatch branch must change a complete, valid result.
    run_neighbor neighbor-wrong k ne : % @ "$file"
    [[ $status == 0 && $(cat "$tmp/out") != "$count" ]]
    wrong=$((wrong+1))
  fi
  echo "$name checked $count groups"
done 3<"$tmp/expected"
for file in "$tmp"/bad-*.parquet; do
  name=${file##*/}
  for exe in "${readers[@]}"; do
    for sched in '' + '^'; do
      run_neighbor "$exe" k ne : % "$sched@" "$tmp/long-0.parquet" "$file"
      assert_stop "$exe"
      run_neighbor "$exe" --by k k ne : '*' "$sched#7" "$tmp/long-0.parquet" "$file"
      assert_stop "$exe"
    done
  done
done
[[ $wrong == 2 ]]
echo "$ok outputs, $stops controlled exits and $wrong detected comparator errors"
