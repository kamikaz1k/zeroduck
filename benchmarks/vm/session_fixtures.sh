#!/bin/bash
# Sessions consume one byte per request. Only fixed-argument file queries
# are supported by these experimental readers. Compare complete frames.
set -euo pipefail
export LC_ALL=C
cd /bench/query-tests
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf '..' >"$tmp/go"
for exe in "$@"; do
  reader=/bench/runtime-bin/$exe
  sha256sum "$reader"
  matches=0 rejects=0
  while IFS=$'\t' read -r id column op value measure mode paths prefix; do
    if [[ $1 != "$exe" || $exe != session-keys || ${QUICK:-0} == 1 ]]; then
      case $mode:$measure in
        *'#d'*|*'#c'*|*:%|*:'*') ;;
        *) ((id<8)) || continue ;;
      esac
    fi
    read -ra files <<<"$paths"
    read -ra extra <<<"$prefix"
    args=("${extra[@]}" "$column" "$op" "$value" "$measure")
    if [[ $mode != simple ]]; then args+=("$mode"); fi
    status=0
    timeout 20 "$reader" "${args[@]}" "${files[@]}" <"$tmp/go" >"$tmp/out" || status=$?
    if [[ ! -f expected/$id ]]; then
      [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "$exe $id reject $status"; exit 1; }
      ((++rejects))
      continue
    fi
    [[ $status == 0 ]] || { echo "$exe $id $column $op $mode failed $status"; exit 1; }
    { cat "expected/$id"; printf '.\n'; cat "expected/$id"; printf '.\n'; } >"$tmp/ref"
    if ! cmp -s "$tmp/ref" "$tmp/out"; then
      if [[ $measure == '*' && $mode == *'#'* ]]; then
        # Treat ordering among equal counts as unspecified. Check direction,
        # multiplicity and the entire membership of each response separately.
        : >"$tmp/0"; : >"$tmp/1"
        awk -v p="$tmp/" '$0=="."{++n;next} n>1{exit 1} {print > (p (n+0))} END{if(n!=2)exit 1}' "$tmp/out"
        sort -S 32M "expected/$id" >"$tmp/canonical"
        for j in 0 1; do
          sort -s -C -t, -k2,2nr "$tmp/$j"
          sort -S 32M "$tmp/$j" | cmp - "$tmp/canonical"
        done
      else
        echo "$exe $id $column $op $mode mismatch"
        cmp "$tmp/ref" "$tmp/out"
      fi
    fi
    ((++matches))
  done <table-cases
  ((matches>100 && rejects>0))
  if [[ $1 == "$exe" && $exe == session-keys && ${QUICK:-0} == 0 ]]; then
    ((matches+rejects==5435))
  fi
  echo "$exe $matches two-request matches and $rejects expected rejections"
done
if [[ ${QUICK:-0} == 0 ]]; then
  rejected=0 accepted=0
  while read -r corrupt key op value measure path; do
    status=0
    timeout 5 "/bench/runtime-bin/$1" "$key" "$op" "$value" "$measure" @ "$path" <"$tmp/go" >"$tmp/out" || status=$?
    if [[ $status == 2 && ! -s "$tmp/out" ]]; then
      ((++rejected))
    elif [[ $corrupt == 0 && $status == 0 && $(grep -cxF . "$tmp/out") == 2 ]]; then
      /bench/runtime-bin/v47 "$key" "$op" "$value" "$measure" @ "$path" >"$tmp/oracle"
      { cat "$tmp/oracle"; printf '.\n';cat "$tmp/oracle"; printf '.\n'; } | cmp - "$tmp/out"
      ((++accepted))
    else
      echo "$path unexpected $status"; exit 1
    fi
  done <damage/cases
  ((accepted+rejected==612))
  echo "$1 mutations $rejected rejected $accepted matched both times"
fi
