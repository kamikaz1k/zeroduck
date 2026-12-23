# Two additional file lists for the existing 14 query definitions.
# Requires scan_cases.sh and alternate_cases.sh. All file names are numeric.
sample_files() {
  local i
  case "$1" in
    adjacent) sample_ids=(61 62 63 64 65 66 67 68) ;;
    spaced) sample_ids=(5 16 27 38 49 60 71 82) ;;
    *) return 2 ;;
  esac
  sample_paths=()
  for i in "${sample_ids[@]}"; do sample_paths+=("$ORIGINAL/$i.parquet"); done
}

sample_setup() {
  local before after count
  alternate_setup "$1"
  count=$((${#args[@]}-${#files[@]}))
  ((count>1 && ${#files[@]}==8 && ${#sample_paths[@]}==8))
  printf -v before "'%s'," "${files[@]}"
  printf -v after "'%s'," "${sample_paths[@]}"
  before=${before%,}
  after=${after%,}
  [[ $sql == *"$before"* ]]
  sql=${sql/"$before"/"$after"}
  [[ $sql != *"$before"* && $sql == *"$after"* ]]
  files=("${sample_paths[@]}")
  args=("${args[@]:0:count}" "${files[@]}")
}

# DuckDB supplies every group at and above the tenth count. Verify a
# complete top ten even if the two engines choose different tied keys.
# $1 contains the complete eligible set, $2 the proposed ten rows.
sample_members() {
  awk -F, -v field="$rank_field" '
    NR==FNR {
      if (NF!=field || $NF!~/^[1-9][0-9]*$/ || ($0 in allowed)) bad=1
      if (FNR>1 && $NF+0>previous) bad=1
      previous=$NF+0
      if (FNR==10) threshold=previous
      if (FNR>10 && previous!=threshold) bad=1
      allowed[$0]=previous
      next
    }
    {
      if (!($0 in allowed) || seen[$0]++) bad=1
      got++
    }
    END {
      if (threshold<1 || got!=10) exit 1
      for (line in allowed)
        if (allowed[line]>threshold && !(line in seen)) exit 1
      exit bad?1:0
    }
  ' "$1" "$2"
}

sample_result() {
  local name=$1 result=$2
  if ((rank_field)); then
    canonicalize_rank "$result"
    if [[ -e $tmp/eligible-$name ]]; then
      sample_members "$tmp/eligible-$name" "$result"
      if [[ -e $tmp/tie-$name ]]; then
        echo "accepted-cutoff $name $(sha256sum <"$result" | cut -d' ' -f1)" >&2
        cp "$tmp/fixed-$name" "$result"
      fi
    fi
  else
    [[ $(wc -l <"$result") == 1 ]]
    grep -Eq '^[0-9]+$' "$result"
  fi
}

sample_sql() {
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $1"
}

sample_references() {
  local name exe schedule mode original cap n size
  local names rows
  printf -v names "'%s'," "${sample_paths[@]}"
  rows=$(sample_sql "SELECT count(*) FROM read_parquet([${names%,}]);")
  [[ $rows =~ ^[1-9][0-9]*$ ]]
  echo "sample $sample $rows" >&2
  sha256sum "${sample_paths[@]}" >&2
  for name in "${cases[@]}"; do
    sample_setup "$name"
    size=0
    if ((rank_field)) && [[ $rank_rows == 10 ]]; then
      [[ $sql == *'LIMIT 10)'* ]]
      cap=11
      while :; do
        sample_sql "${sql/LIMIT 10/LIMIT $cap}" >"$tmp/window"
        n=$(wc -l <"$tmp/window")
        ((n>=10 && n<=cap))
        sort -C -s -t, -k"$rank_field,${rank_field}nr" "$tmp/window"
        awk -F, 'NR==10 {cut=$NF+0} NR<=10 || $NF+0==cut' "$tmp/window" >"$tmp/eligible-$name"
        size=$(wc -l <"$tmp/eligible-$name")
        if ((size<n || n<cap)); then break; fi
        cap=$((cap*2))
        ((cap<=1048576))
      done
      # A deterministic representative is used only for cross-pass digests.
      # Each actual ten-row output must pass the membership proof first.
      if ((size>10)); then
        sort -t, -k"$rank_field,${rank_field}nr" "$tmp/eligible-$name" >"$tmp/tie-$name"
        head -10 "$tmp/tie-$name" | sort >"$tmp/fixed-$name"
        sample_members "$tmp/eligible-$name" "$tmp/fixed-$name"
      fi
    fi
    sample_sql "$sql" >"$tmp/oracle-$name"
    sample_result "$name" "$tmp/oracle-$name"
    echo "oracle $name $(sha256sum <"$tmp/oracle-$name" | cut -d' ' -f1) $(wc -l <"$tmp/oracle-$name") $size" >&2
    mode=$((${#args[@]}-${#files[@]}-1))
    original=${args[mode]}
    [[ $original == +* ]]
    for exe in table "$reader"; do
      for schedule in + '^'; do
        args[mode]="$schedule${original:1}"
        timeout 120 "$tmp/$exe" "${args[@]}" >"$tmp/answer"
        sample_result "$name" "$tmp/answer"
        cmp "$tmp/oracle-$name" "$tmp/answer"
        echo "verified $name $exe $schedule" >&2
      done
    done
  done
}
