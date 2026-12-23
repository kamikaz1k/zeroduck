#!/bin/bash
# A serial per-value trace also checks the result of each checksum step.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/stripe/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/stripe.sha256)
for reader in v47 stripe-{simple,plain,dual,hit,portable,missing,sample,trace,wrong}; do
  cp "/binset/$reader" "$tmp/"
  sha256sum "$tmp/$reader"
done
sha256sum ./duckdb "$tmp/expected"
grep -m1 -w crc32 /proc/cpuinfo
matched=0
rejected=0
detected=0
traced=0
while read -r label n pairs <&3; do
  file="$tmp/$label.parquet"
  echo "$label $n $pairs" >&2
  [[ $(wc -c <"$tmp/$label.pairs") == $((16*pairs)) ]]
  ./duckdb -batch -bail -csv -noheader -c "SELECT count(DISTINCT s) FROM read_parquet('$file') WHERE s<>''::BLOB" >"$tmp/ref"
  printf '%s\n' "$n" | cmp - "$tmp/ref"
  for variant in trace sample wrong; do
    timeout 60 env -i "$tmp/stripe-$variant" s ne : % @ "$file" >"$tmp/out" 2>"$tmp/actual"
    cmp "$tmp/out" "$tmp/ref"
    [[ $(wc -c <"$tmp/actual") == $((16*pairs)) ]]
    if [[ $variant == wrong && $pairs != 0 ]]; then
      if cmp -s "$tmp/actual" "$tmp/$label.pairs"; then exit 1; fi
      detected=$((detected+1))
    else
      cmp "$tmp/actual" "$tmp/$label.pairs"
      traced=$((traced+pairs))
    fi
    matched=$((matched+1))
  done
  files=()
  for i in {1..8}; do
    ln "$file" "$tmp/check-$label-$i.parquet"
    files+=("$tmp/check-$label-$i.parquet")
  done
  for exe in v47 stripe-{simple,plain,dual,hit,portable,missing}; do
    for mode in '' + '^'; do
      for vars in blank full; do
        opts=(-i)
        if [[ $vars == full ]]; then
          opts=(STRIPE_ENV_{1..37}=probe)
        fi
        status=0
        timeout 60 env "${opts[@]}" "$tmp/$exe" s ne : % "$mode@" "${files[@]}" >"$tmp/out" || status=$?
        if [[ $exe == stripe-hit && $pairs != 0 ]]; then
          [[ $status == 2 && ! -s $tmp/out ]]
          rejected=$((rejected+1))
        else
          [[ $status == 0 ]]
          cmp "$tmp/out" "$tmp/ref"
          matched=$((matched+1))
        fi
      done
    done
  done
  echo "$label $pairs hash pairs, $n distinct"
done 3<"$tmp/expected"
[[ $detected == 3 && $matched == 207 && $rejected == 18 && $traced -gt 33000 ]]
echo "$traced checked hash pairs, $matched exact counts, $rejected expected exits, $detected deliberately wrong traces"
