#!/bin/bash
# Exercise the installed CLI without a repository, packer, shell in PATH
# or implicit sample data. Then exercise the compatibility adapter separately.
set -euo pipefail
if [[ ${1:-} == --apple ]]; then
  cd "$(dirname "$0")/../.."
  mkdir -p .build/vm-input
  stage=$(mktemp -d .build/vm-input/native-cli.XXXXXXXX)
  trap 'rm -rf -- "$stage"' EXIT
  chmod 755 "$stage"
  mkdir "$stage"/{bin,engine,examples}
  cp bin/zeroduck "$stage/bin/"
  cp engine/repl.sh "$stage/engine/"
  cp examples/{orders,customer_segments}.parquet "$stage/examples/"
  cp zeroduck table tests/sql/native.sh "$stage/"
  container exec zerolang-parquet bash "/inputs/$(basename "$stage")/native.sh" --guest
  exit
fi
[[ $(uname -sm) == 'Linux aarch64' ]]
if [[ ${1:-} == --guest ]]; then
  cd "$(dirname "$0")"
elif [[ ${1:-} == --linux ]]; then
  cd "$(dirname "$0")/../.."
else
  exit 2
fi
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cp bin/zeroduck "$tmp/reader"
cp examples/orders.parquet "$tmp/-orders with spaces"
cp examples/customer_segments.parquet "$tmp/d"
cd "$tmp"
export LC_ALL=C
cli=(env -i PATH=/nonexistent "$tmp/reader")
f="-orders with spaces"
q='SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;'
distinct='SELECT count(DISTINCT region) FROM t'
join='SELECT d.segment_id, count(*), sum(t.amount) FROM t JOIN d USING (customer_id) GROUP BY 1 ORDER BY 1'
rows=$'10,2,100\n20,2,219\n30,1,NULL'
accepted=0
refused=0
accept() {
  local expected=$1
  shift
  "$@" </dev/null >"$tmp/result"
  printf '%s\n' "$expected" | cmp - "$tmp/result"
  ((accepted+=1))
}
reject() {
  local code=0
  "$@" </dev/null >"$tmp/result" 2>"$tmp/error" || code=$?
  if [[ $code != 2 || -s $tmp/result ]]; then
    printf 'Unexpected result (exit %s) for %s\n' "$code" "$*" >&2
    exit 1
  fi
  ((refused+=1))
}
accept 3,100 "${cli[@]}" -q "$q" -- "$f"
accept 6,200 "${cli[@]}" --sql "$q" -- "$f" "$f"
accept "$rows" "${cli[@]}" -q "$join" --dimension d -- "$f"
accept 5 "${cli[@]}" --dimension d -q 'SELECT count(*) FROM t JOIN d USING(customer_id)' -- "$f"
accept 2 "${cli[@]}" --scratch-mib 0 -q "$distinct" -- "$f"
accept 2 "${cli[@]}" -q "$distinct" --spill-rows 1 -- "$f"
accept 2 "${cli[@]}" --scratch-mib 64 --spill-rows 2 --max-replays 0 -q "$distinct" -- "$f"
reject "${cli[@]}" -q "$q"
reject "${cli[@]}" --sql "$q" '' '' "$f"
reject "${cli[@]}" -q "$q" -- missing
reject "${cli[@]}" -q "$q $q" -- "$f"
reject "${cli[@]}" --scratch-mib 8796093022208 -q "$q" -- "$f"
reject "${cli[@]}" --scratch-mib 0 --spill-rows 1 -q "$distinct" -- "$f"
reject "${cli[@]}" --max-replays 1/2 -q "$distinct" -- "$f"
reject "${cli[@]}" --spill-rows 1048577 -q "$distinct" -- "$f"
reject "${cli[@]}" --spill-rows 1 --dimension d -q "$join" -- "$f"
reject "${cli[@]}" --files-from x -q "$q" -- "$f"
reject "${cli[@]}" --r2-pin x -q "$q" -- "$f"
cd - >/dev/null
unset ZEROLANG_READER ZERODUCK_SQL_READER
accept 3,100 ./zeroduck -q "$q"
accept "$rows" ./zeroduck --dimension examples/customer_segments.parquet -q "$join"
accept 2 ./zeroduck --scratch-mib 0 -q "$distinct"
accept 2 ./zeroduck --max-replays 0 -q "$distinct"
accept 2 ./zeroduck --scratch-mib 64 --spill-rows 2 --max-replays 0 -q "$distinct"
printf '%s\n.quit\n' "$join" | ./zeroduck --dimension examples/customer_segments.parquet >"$tmp/session"
printf '%s\n' "$rows" | cmp - "$tmp/session"
echo "Passed $accepted one-shot queries, $refused clean refusals and one prompt join"
