#!/bin/bash
# A single short page distinguishes empty, partial and full batch drains.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/gather/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/gather.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 gather-{eight,sixteen,plain,guard}); fi
routes=(any full partial empty shift past over)
for reader in "${readers[@]}" "${routes[@]/#/gather-}"; do cp "/binset/$reader" "$tmp/"; done
sha256sum ./duckdb "$tmp"/gather-* "$tmp/expected"
probe(){
  local reader=$1 expect=$2 status=0
  timeout 15 "$tmp/$reader" --by s s ne : n "$sched#c64" "$tmp/$file" | cat >"$tmp/out" || status=$?
  [[ $expect == "$status" ]] || { echo "$file $reader $sched expected $expect got $status" >&2; exit 1; }
  if ((status)); then
    [[ ! -s "$tmp/out" ]]
  else
    sort -t, -k3,3nr -s -C "$tmp/out"
    sort "$tmp/out" | cmp "$tmp/ref" -
  fi
}
tested=0
while read -r file shape n groups digest <&3; do
  [[ -z ${ONLY:-} || $file == "$ONLY" ]] || continue
  ./duckdb -batch -bail -csv -noheader -c "SET threads=1; SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)
     FROM read_parquet('$tmp/$file') WHERE s<>''::BLOB GROUP BY 1,2;" | sort >"$tmp/ref"
  [[ $(wc -l <"$tmp/ref") == "$groups" && $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  for sched in '' + '^'; do
    for reader in "${readers[@]}"; do probe "$reader" 0; done
    for route in "${routes[@]}"; do
      expect=0
      if [[ $shape != nullable ]]; then
        case "$route" in
          any|shift|past) if ((n)); then expect=2; fi ;;
          full) if ((n>=8)); then expect=2; fi ;;
          over) if ((n>8)); then expect=2; fi ;;
          partial) if ((n%8)); then expect=2; fi ;;
          empty) if ((n%8==0)); then expect=2; fi ;;
        esac
      fi
      probe "gather-$route" "$expect"
    done
  done
  echo "$file all three schedules, $n selected, $groups groups, all detectors passed $digest"
  ((++tested))
done 3<"$tmp/expected"
((tested>0))
[[ -n ${ONLY:-} || $tested == "$(wc -l <"$tmp/expected")" ]]
# Include a truncated file after at least one complete drain.
head -c 60 "$tmp/dense-17.parquet" >"$tmp/short"
for r in "${readers[@]}"; do
  for sched in '' + '^'; do
    status=0
    timeout 15 "$tmp/$r" --by s s ne : n "$sched#c64" "$tmp/dense-17.parquet" "$tmp/short" >"$tmp/out" || status=$?
    [[ $status == 2 && ! -s "$tmp/out" ]]
  done
done
echo 'Late truncation rejected before output'
