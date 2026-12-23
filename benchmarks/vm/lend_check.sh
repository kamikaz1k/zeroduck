#!/bin/bash
# Verify counts before benchmarking. The helper experiments use no timing probe.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/lend/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/lend.sha256)
good=(v47 lend-{one,pages,soon,fail,clean} "$@")
for exe in "${good[@]}" lend-{start,child,finish,lost,dirty,extra}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; wrong=0
run_lend() {
  status=0
  timeout 80 "$tmp/$1" k "$op" "$arg" "$2" "$3@" "${files[@]}" >"$tmp/out" || status=$?
}
# Seven small files of the same schema leave workers free to help.
for i in {1..7}; do
  ln "$tmp/pad.parquet" "$tmp/little-$i.parquet"
  ln "$tmp/required.parquet" "$tmp/req-$i.parquet"
done
while read -r shape rows distinct all yes net <&3; do
  case $shape in
    plain|uncompressed|reuse|alternating) files=("$tmp/$shape.parquet" "$tmp"/req-*.parquet) ;;
    *) files=("$tmp/$shape.parquet" "$tmp"/little-*.parquet) ;;
  esac
  printf -v names "'%s'," "${files[@]}"
  from="FROM read_parquet([${names%,}],binary_as_string=true)"
  sql="SELECT count(DISTINCT k) FILTER (WHERE k<>''),count(DISTINCT k),count(DISTINCT k) FILTER (WHERE starts_with(k,'yes/')),count(DISTINCT k) FILTER (WHERE contains(k,'.net/')) $from;"
  ./duckdb -batch -bail -csv -noheader -c "$sql" >"$tmp/duck"
  printf '%s,%s,%s,%s\n' "$distinct" "$all" "$yes" "$net" | cmp - "$tmp/duck"
  for task in nonempty all starts contains; do
    case $task in
      nonempty) op=ne; arg=:; n=$distinct ;;
      all) op=starts_with; arg=:; n=$all ;;
      starts) op=starts_with; arg=:yes/; n=$yes ;;
      contains) op=contains; arg=:.net/; n=$net ;;
    esac
    printf '%s\n' "$n" >"$tmp/ref"
    for exe in "${good[@]}"; do
      for sched in '' + '^'; do
        echo "$shape $task $exe $sched" >&2
        run_lend "$exe" % "$sched"
        [[ $status == 0 ]]
        cmp "$tmp/out" "$tmp/ref"
        ok=$((ok+1))
      done
    done
  done
  op=ne; arg=:
  printf '%s\n' "$distinct" >"$tmp/ref"
  for sched in + '^'; do
    run_lend lend-pages %4 "$sched"
    [[ $status == 0 ]]
    cmp "$tmp/out" "$tmp/ref"
    ok=$((ok+1))
  done
  for exe in start child finish lost dirty extra; do
    case "$shape/$exe" in
      tiny/start|plain/start|plain/child|plain/finish|plain/dirty|checked/finish|alternating/finish|middle/finish|end/finish) want=stop ;;
      plain/lost|begin/extra) want=wrong ;;
      dict/start|v2/start|uncompressed/start|tiny/child|dict/child|v2/child|uncompressed/child) want=pass ;;
      *) continue ;;
    esac
    echo "$shape $exe $want" >&2
    # A spare token needs another worker to have finished. Keep
    # scheduling variation separate from a wrong result or a signal.
    for attempt in {1..6}; do
      run_lend "lend-$exe" % +
      [[ $status == 0 || $status == 2 ]]
      if [[ $status == 2 ]]; then [[ $want == stop && ! -s $tmp/out ]]; break; fi
      if ! cmp -s "$tmp/out" "$tmp/ref"; then [[ $want == wrong && -s $tmp/out ]]; break; fi
      [[ $want == pass ]] && break
    done
    case $want in
      stop) [[ $status == 2 ]]; stops=$((stops+1));;
      wrong) [[ $status == 0 ]] && ! cmp -s "$tmp/out" "$tmp/ref" || exit 1
             wrong=$((wrong+1));;
      pass) [[ $status == 0 ]]; cmp "$tmp/out" "$tmp/ref"; ok=$((ok+1));;
    esac
    echo "$shape $exe $want on attempt $attempt"
  done
  echo "$shape $rows rows matched"
done 3<"$tmp/expected"
files=("$tmp/damaged.parquet" "$tmp"/little-*.parquet)
for exe in "${good[@]}"; do
  for sched in '' + '^'; do
    run_lend "$exe" % "$sched"
    [[ $status == 2 && ! -s $tmp/out ]]
    stops=$((stops+1))
  done
done
files=("$tmp/plain.parquet" "$tmp"/little-*.parquet)
for exe in "${good[@]}"; do
  run_lend "$exe" % +
  [[ $status == 2 && ! -s $tmp/out ]]
  stops=$((stops+1))
done
((ok==11*(12*${#good[@]}+2)+7 && stops==4*${#good[@]}+9 && wrong==2))
echo "$ok correct, $stops expected exits and $wrong deliberately wrong totals detected"
