#!/bin/bash
# Price launching and acknowledging the original argument vectors. Separately
# compare the complete real readers and DuckDB on small warm Parquet files.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/channel_client.sh
source /scripts/vm/clock.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
queries=("$@")
[[ ${#queries[@]} == 18 ]]
cp /inputs/counter/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/counter.sha256)
for exe in launch-{cli,frame,child} v47 channel-fresh; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe" >&2
done
sha256sum ./duckdb /inputs/counter.sha256 >&2
for exe in launch-frame launch-child; do
  for invalid in '00000' '00000000' '00000009noend' '00000001x'; do
    status=0
    printf %s "$invalid" | timeout 10 "$tmp/$exe" >"$tmp/control" || status=$?
    [[ $status == 2 && ! -s $tmp/control ]]
  done
  channel_frame s ne : '*' @ /nonexistent-probe-path | timeout 10 "$tmp/$exe" >"$tmp/control"
  printf '.\n' | cmp - "$tmp/control"
done
mkfifo "$tmp/request"
clock_start
coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader 2>&1; }
input=${DB[1]} output=${DB[0]} pid=$DB_PID
printf "SET threads=8; SELECT current_setting('threads');\n" >&"$input"
read -r -t 90 line <&"$output"
[[ $line == 8 ]]

real=()
for part in tail one reverse; do
  for q in count empty x values nonneg users; do real+=("$part-$q"); done
done
small_query() {
  local part=${1%%-*} shape=${1#*-} file select='count(*)' filt
  file=$tmp/$part.parquet
  case $shape in
    count) args=(s ne : '*'); filt="s <> ''::BLOB" ;;
    empty) args=(s eq : '*'); filt="s = ''::BLOB" ;;
    x) args=(s eq :x '*'); filt="s = 'x'::BLOB" ;;
    values) args=(s ne : %); select='count(DISTINCT s)'; filt="s <> ''::BLOB" ;;
    nonneg) args=(n ge 0 '*'); filt='n>=0' ;;
    users) args=(n nn 0 %); select='count(DISTINCT n)'; filt='n IS NOT NULL' ;;
    *) exit 2 ;;
  esac
  args+=(@ "$file")
  sql="SELECT $select FROM read_parquet('$file') WHERE $filt;"
}
query_duck() {
  local line
  printf '.once %s/out\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
  read -r -t 90 line <&"$output"
  [[ $line == DONE ]]
}
for item in "${real[@]}"; do
  small_query "$item"
  query_duck
  [[ $(wc -l <"$tmp/out") == 1 ]] && grep -Eq '^[0-9]+$' "$tmp/out"
  cp "$tmp/out" "$tmp/ref-$item"
  echo "answer $item $(cat "$tmp/out")" >&2
done

echo 'kind,side,pass,seat,engine,item,case,bytes,us'
for kind in launch real; do
  if [[ $kind == launch ]]; then
    list=("${queries[@]}"); engines=(launch-cli launch-frame launch-child)
  else
    list=("${real[@]}"); engines=(v47 duck channel-fresh)
  fi
  for side in a b; do
    if [[ $side == a ]]; then plan=(120 201 012 021 210 102)
    else plan=(021 210 102 120 201 012); fi
    for ((pass=0;pass<=24;++pass)); do
      order=012
      if ((pass)); then order=${plan[(pass-1)%6]}; fi
      for position in 0 1 2; do
        engine=${engines[${order:position:1}]}
        for ((index=0;index<18;++index)); do
          if [[ $side == a ]]; then item=${list[index]}
          else item=${list[17-index]}; fi
          if [[ $kind == real ]]; then small_query "$item"; else scan_setup "$item"; fi
          channel_size "${args[@]}"
          clock_now
          start=$stamp
          case $engine in
            duck) query_duck ;;
            launch-cli|v47) "$tmp/$engine" "${args[@]}" >"$tmp/out" ;;
            *)
              if ((index==0)); then
                exec {receive}< <(exec "$tmp/$engine" <"$tmp/request")
                job=$!
                exec {send}>"$tmp/request"
              fi
              channel_request "${args[@]}" >&"$send"
              channel_result >"$tmp/out"
              if ((index==17)); then
                exec {send}>&-
                wait "$job"
                exec {receive}<&-
              fi ;;
          esac
          clock_now
          elapsed=$((stamp-start))
          ((elapsed>0))
          if [[ $kind == real ]]; then
            read -r reply <"$tmp/out"
            read -r correct <"$tmp/ref-$item"
            [[ $reply == "$correct" ]]
            cmp "$tmp/out" "$tmp/ref-$item"
          else
            [[ ! -s $tmp/out ]]
          fi
          echo "$kind,$side,$pass,$position,$engine,$index,$item,$channel_bytes,$elapsed"
        done
      done
    done
  done
done
printf '.quit\n' >&"$input"
wait "$pid"
clock_stop
echo 'Verified all three no-query controls and small Parquet answers' >&2
