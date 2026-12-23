#!/bin/bash
set -euo pipefail
cd /bench
for op in eq ne starts_with contains; do
  literal=:
  case "$op" in
    starts_with) literal=:http:// ;;
    contains) literal=:news ;;
  esac
  args=(URL "$op" "$literal" ResolutionWidth +@ real/hits/[0-7].parquet)
  ./table "${args[@]}" >/tmp/ref
  : >/tmp/pc
  for trial in {1..6}; do
    ./profile-byte "${args[@]}" >/tmp/out 2>>/tmp/pc
    cmp /tmp/ref /tmp/out
  done
  echo "$op"
  od -An -v -tu8 -w8 /tmp/pc
done
