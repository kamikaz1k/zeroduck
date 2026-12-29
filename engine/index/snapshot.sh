#!/bin/bash
# Administrative functions, not a SQL parser. Linux guest, one trusted writer.
# A snapshot is a checked sha256sum list, immutable for the reader's lifetime.
# The path syntax here is deliberately narrower than ZeroDuck's.
set -euo pipefail
export LC_ALL=C
read_manifest(){
  local list=$1 row pattern='^([0-9a-f]{64})  ([a-zA-Z0-9_./-]+)$'
  live=(); ids=()
  while IFS= read -r row || [[ -n $row ]]; do
    # Whitespace in a path must never resolve to a different file during
    # admission and execution. Accept exactly the text-mode separator.
    [[ $row =~ $pattern && ${BASH_REMATCH[2]} != -* ]] || return 2
    ids+=("${BASH_REMATCH[1]}"); live+=("${BASH_REMATCH[2]}")
    (( ${#live[@]} <= 256 )) || return 2
  done <"$list"
  (( ${#live[@]} >= 1 )) || return 2
}
inspect_snapshot(){
  local i
  read_manifest "$1" || return 2
  # Verify the exact pairs we will pass to the scanner.
  for i in "${!live[@]}";do
    printf '%s  %s\n' "${ids[i]}" "${live[i]}"
  done | sha256sum --check --strict --quiet - >&2 || return 2
}
digest(){ sha256sum <"$1" | cut -d' ' -f1; }
# Cold cache uses the bundled grouping reader. A generation never depends
# on temporary keys after publication. All source fields must be signed INT32.
refresh(){
  local dir=$1 col=$2 i identity segment pending
  local group=./zero merger=./build format=${FORMAT:-text}
  case "$format" in
    binary)
      group=./extract; merger=./fold
      if [[ ${ONE_WRITER:-0} == 1 ]];then group=./one;fi
      ;;
    text) ;;
    *) return 2 ;;
  esac
  [[ $col =~ ^[a-zA-Z_][a-zA-Z_0-9]*$ ]] || return 2
  mkdir -p "$dir/partial/$col/$format" "$dir/objects"
  pending=$(mktemp -d "$dir/objects/new.XXXXXXXX")
  local -a inputs=()
  local added=0
  for i in "${!live[@]}"; do
    identity=${ids[i]}
    segment=$dir/partial/$col/$format/$identity
    if [[ ! -f $segment || ! -f $segment.check ]] || [[ $(digest "$segment") != "$(cat "$segment.check")" ]]; then
      "$group" --sql "SELECT \"$col\",count(*) FROM t GROUP BY \"$col\";" '' '' "${live[i]}" >"$pending/key" || return 2
      digest "$pending/key" >"$pending/check" || return 2
      mv "$pending/key" "$segment" || return 2
      mv "$pending/check" "$segment.check" || return 2
      ((++added))
    fi
    inputs+=("$segment")
  done
  "$merger" "${inputs[@]}" >"$pending/index" || return 2
  ./probe "$pending/index" </dev/null >/dev/null || return 2
  publish_verified "$dir" "$col" "$pending" "$added"
}
publish_verified(){
  local dir=$1 col=$2 pending=$3 added=$4 digest gen
  digest=$(digest "$pending/index") || return 2
  printf '%s\n' "$col" "$digest" "${ids[@]}" >"$pending/metadata"
  gen=$(digest "$pending/metadata") || return 2
  if [[ -d $dir/objects/$gen ]]; then
    cmp "$pending/index" "$dir/objects/$gen/index" || return 2
    cmp "$pending/metadata" "$dir/objects/$gen/metadata" || return 2
    rm "$pending/index" "$pending/metadata"; rmdir "$pending"
  else
    mv "$pending" "$dir/objects/$gen" || return 2
  fi
  printf '%s\n' "$gen" >"$dir/next"
  # Fault injection for the interrupted publication test.
  if [[ ${INTERRUPT_BEFORE_PUBLISH:-0} == 1 ]]; then return 3; fi
  mv -f "$dir/next" "$dir/current" || return 2
  echo "published $gen new=$added files=${#ids[@]}" >&2
}
valid_catalog(){
  local file=$1 col=$2 count=$3
  case "$col" in
    *@groups) [[ $(head -c4 "$file") == ZDG1 ]] ;;
    *@pages) [[ $(head -c4 "$file") == ZDP1 ]] ;;
    *)
      ./probe "$file" </dev/null >/dev/null &&
      [[ $(od -An -j4 -N4 -tu4 "$file" | tr -d ' ') == "$count" ]]
      ;;
  esac
}
# Check the complete generation and pin it. Unknown identities are unconditional
# scan inputs (-1). Removals vanish, duplicate paths keep their multiplicity.
pin(){
  local dir=$1 col=$2 gen="" index slot hash i head
  local -a meta=()
  local -A ordinal=()
  catalog=-
  ordered=0
  slots=()
  if [[ -s $dir/current ]]; then gen=$(<"$dir/current"); fi
  if [[ $gen =~ ^[0-9a-f]{64}$ ]]; then
    local folder=$dir/objects/$gen
    if [[ -f $folder/metadata && -f $folder/index && $(digest "$folder/metadata") == "$gen" ]]; then
      mapfile -t meta <"$folder/metadata"
      if [[ ${#meta[@]} -ge 3 && ${#meta[@]} -le 258 && ${meta[0]} == "$col" && $(digest "$folder/index") == "${meta[1]}" ]] &&
         valid_catalog "$folder/index" "$col" "$((${#meta[@]}-2))";then
        catalog=$folder/index
        if (( ${#ids[@]} == ${#meta[@]}-2 )); then
          ordered=1
          for i in "${!ids[@]}"; do
            if [[ ${ids[i]} != "${meta[i+2]}" ]];then ordered=0;break;fi
          done
        fi
        for ((i=2;i<${#meta[@]};i++)); do ordinal[${meta[i]}]=$((i-2)); done
      fi
    fi
  fi
  for hash in "${ids[@]}"; do
    slot=${ordinal[$hash]:--1}
    slots+=("$slot")
  done
}
# The native binder only compacts an exactly ordered manifest. A partially
# indexed or reordered request runs unpruned. The external replay separately
# exercises ordinal remapping and selective inclusion of uncovered files.
locator(){
  if [[ $ordered == 1 && $catalog != - ]];then printf '%s:%s' "$1" "$catalog";fi
}
# Attach the exact number of row groups per ordered input occurrence.
# The caller verifies every identity and group boundary at publication.
attach_spans(){
  local file=$1 count sum=0 v magic=ZDG1
  shift
  (( $# >= 1 && $# <= 256 )) || return 2
  if [[ $(head -c4 "$file") == ZDP1 ]];then
    # The page pilot also requires an exact independent content digest.
    magic=ZDP1
  else
    ./probe "$file" </dev/null >/dev/null || return 2
  fi
  count=$(od -An -j4 -N4 -tu4 "$file" | tr -d ' ')
  for v in "$@";do
    [[ $v =~ ^[1-9][0-9]{0,2}$ ]] && (( v <= 256 )) || return 2
    ((sum+=v))
  done
  (( sum == count )) || return 2
  printf '%s' "$magic"
  tail -c +5 "$file"
  for v in "$@";do
    printf '%b' "$(printf '\\%03o\\%03o' "$((v%256))" "$((v/256))")"
  done
}
