#!/bin/bash
# Run inside the restricted ARM64 container. No host parser sees test bytes.
set -euo pipefail
cd /bench/parquet-testing
ulimit -c 0 -f 1024 -t 10
export HOME=/tmp LC_ALL=C
oracle() {
  timeout -k 1 5 /bench/duckdb -batch -noheader -csv -nullvalue NULL -c "SET threads=1; SET memory_limit='256MB'; SET autoinstall_known_extensions=false; SET autoload_known_extensions=false; $1" 2>/tmp/oracle-err
}
printf 'file\tsha256\tcolumn\toracle\treader\tresult\n'
while read -r file; do
  [[ $file =~ ^[A-Za-z0-9_./-]+$ ]] || exit 1
  col=id
  ref=''
  kind=malformed
  if [[ $file == data/* ]]; then
    kind=oracle-error
    if field=$(oracle "SELECT column_name FROM (DESCRIBE SELECT * FROM read_parquet('$file')) WHERE column_type IN ('INTEGER','BIGINT','SMALLINT') AND regexp_full_match(column_name,'[A-Za-z_][A-Za-z_0-9]*') LIMIT 1"); then
      kind=no-integer
      if [[ $field =~ ^[A-Za-z_][A-Za-z_0-9]*$ ]]; then
        col=$field
        kind=oracle-error
        # Materialize the projection before applying IS NOT NULL. DuckDB 2.0.1
        # can discard non-NULL rows with pushdown on the two V1 checksum files.
        # See double_oracle.sh for the independent unfiltered control.
        if ref=$(oracle "CREATE TEMP TABLE projected AS SELECT \"$col\" AS v FROM read_parquet('$file'); SELECT count(*),sum(v),count(v) FROM projected WHERE v IS NOT NULL"); then kind=integer; fi
      fi
    fi
  fi
  status=0
  timeout -k 1 3 "${ENGINE:-/bench/table}" "$col" nn 0 "$col" "$file" >/tmp/answer 2>/tmp/err || status=$?
  if [[ $status == 2 && ! -s /tmp/answer ]]; then result=rejected
  elif [[ $status == 124 || $status == 137 ]]; then result=timeout-or-kill
  elif ((status>=128)); then result=crash
  elif [[ $status != 0 ]]; then result=unexpected-error
  elif [[ $kind != integer ]]; then result=unverified
  elif [[ $(cat /tmp/answer) == "$ref" ]]; then result=matched
  else result=mismatch; fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$file" "$(sha256sum "$file" | cut -d' ' -f1)" "$col" "$kind" "$status" "$result"
done < <(find data bad_data -type f -name '*.parquet' | sort)
