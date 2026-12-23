#!/bin/bash
# A helper may add only the first occurrences won during this request.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/lend/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/lend.sha256)
for i in {1..7}; do
  ln "$tmp/pad.parquet" "$tmp/pad-$i.parquet"
  ln "$tmp/required.parquet" "$tmp/req-$i.parquet"
done
readers=(channel-idle channel-next channel-lend channel-pages)
for exe in "${readers[@]}" channel-hitlend channel-hitpages; do
  cp "/binset/$exe" "$tmp/"
done
sha256sum "$tmp"/channel-* ./duckdb "$tmp/expected"
: >"$tmp/stream"
: >"$tmp/answer"
n=0
while read -r shape rows distinct all yes net <&3; do
  case $shape in
    plain|uncompressed|reuse|alternating) files=("$tmp/$shape.parquet" "$tmp"/req-*.parquet) ;;
    *) files=("$tmp/$shape.parquet" "$tmp"/pad-*.parquet) ;;
  esac
  printf -v names "'%s'," "${files[@]}"
  sql="SELECT count(DISTINCT k) FILTER (WHERE k<>''),count(DISTINCT k),
       count(DISTINCT k) FILTER (WHERE starts_with(k,'yes/')),
       count(DISTINCT k) FILTER (WHERE contains(k,'.net/')),
       count(*) FILTER (WHERE k<>'') FROM read_parquet([${names%,}],binary_as_string=true)"
  ./duckdb -batch -bail -noheader -csv -c "SET threads=8; $sql" >"$tmp/oracle"
  line=$(cat "$tmp/oracle")
  count=${line##*,}
  [[ $count =~ ^[0-9]+$ && $line == "$distinct,$all,$yes,$net,$count" ]]
  for sched in + '^' ''; do
    for kind in distinct rows all prefix contains again; do
      measure=%
      case $kind in
        distinct|again) op=ne; val=:; target=$distinct ;;
        rows) op=ne; val=:; target=$count; measure='*' ;;
        all) op=starts_with; val=:; target=$all ;;
        prefix) op=starts_with; val=:yes/; target=$yes ;;
        contains) op=contains; val=:.net/; target=$net ;;
      esac
      channel_frame k "$op" "$val" "$measure" "$sched@" "${files[@]}" >"$tmp/current"
      cat "$tmp/current" >>"$tmp/stream"
      printf '%d\n.\n' "$target" >>"$tmp/answer"
      if [[ $shape == plain && $kind == distinct ]]; then
        cp "$tmp/current" "$tmp/${sched}plain"
        printf '%d\n.\n' "$target" >"$tmp/plain-answer"
      fi
      if [[ $shape == tiny && $kind == rows && $sched == + ]]; then
        cp "$tmp/current" "$tmp/start"
        printf '%d\n.\n' "$target" >"$tmp/first"
      fi
      n=$((n+1))
    done
  done
done 3<"$tmp/expected"
[[ $n == 198 ]]
for exe in "${readers[@]}"; do
  timeout 90 "$tmp/$exe" <"$tmp/stream" >"$tmp/result"
  cmp "$tmp/answer" "$tmp/result"
  for sched in + '^' ''; do
    for shape in damaged plain; do
      # Plain has a required key while the padding here has optional keys.
      cat "$tmp/${sched}plain" >"$tmp/bad"
      channel_frame k ne : % "$sched@" "$tmp/$shape.parquet" "$tmp"/pad-*.parquet >>"$tmp/bad"
      cat "$tmp/start" >>"$tmp/bad"
      status=0
      timeout 30 "$tmp/$exe" <"$tmp/bad" >"$tmp/out" || status=$?
      [[ $status == 2 ]]
      cmp "$tmp/out" "$tmp/plain-answer"
    done
  done
  echo "$exe $n complete replies and 6 terminal failures verified"
done

# The parent trap fires only when a helper contributed a new distinct key.
# Scheduling may leave the entire chunk with its owner. Every such attempt
# must return the exact result and leave the next request unaffected.
for exe in channel-hitlend channel-hitpages; do
  cat "$tmp/start" "$tmp/plain" "$tmp/start" >"$tmp/serial"
  timeout 30 "$tmp/$exe" <"$tmp/serial" >"$tmp/out"
  cat "$tmp/first" "$tmp/plain-answer" "$tmp/first" | cmp - "$tmp/out"
  for sched in + '^'; do
    cat "$tmp/start" "$tmp/${sched}plain" "$tmp/start" >"$tmp/attempt"
    for attempt in {1..12}; do
      status=0
      timeout 30 "$tmp/$exe" <"$tmp/attempt" >"$tmp/out" || status=$?
      if [[ $status == 2 ]]; then
        cmp "$tmp/out" "$tmp/first"
        break
      fi
      [[ $status == 0 ]]
      cat "$tmp/first" "$tmp/plain-answer" "$tmp/first" | cmp - "$tmp/out"
    done
    [[ $status == 2 ]]
    echo "$exe $sched proved a helper contribution on attempt $attempt"
  done
done
echo "$((n*${#readers[@]})) replies, 24 terminal failures and 4 helper contributions checked"
