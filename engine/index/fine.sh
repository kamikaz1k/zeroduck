#!/bin/bash
# Offline group and page pilots. Source after snapshot.sh. The writer
# supplies a decimal row-group count per file occurrence, one per line.
# The reader checks every supplied selector length against the footer.
set -euo pipefail
extract_one(){
  local kind=$1 col=$2 file=$3 count=$4 dest=$5
  local zeroes j selector segment b reader=./extract
  if [[ ${ONE_WRITER:-0} == 1 ]];then reader=./one;fi
  local sql="SELECT \"$col\",count(*) FROM t GROUP BY \"$col\";"
  printf -v zeroes '%0*d' "$count" 0
  for ((j=0;j<count;j++));do
    printf -v segment '%s/%03d.keys' "$dest" "$j"
    selector=${zeroes:0:count-j-1}1${zeroes:0:j},
    if [[ $kind == groups ]];then
      "$reader" --sql "$sql" "$selector" '' "$file" >"$segment" || return 2
    elif [[ ${ONE_WRITER:-0} == 1 ]];then
      for b in {0..7};do
        ./cut-one --sql "$sql" "$selector" "$b" "$file" || return 2
      done >"$segment"
    else
      for b in {0..7};do
        ./cut --sql "$sql" "$selector" "$b" "$file" >"$dest/scratch" || return 2
        if [[ -s $dest/scratch ]];then cat "$dest/scratch" || return 2
        else printf '\004\000\000\000';fi
      done >"$segment"
    fi
  done
  if [[ -f $dest/scratch ]];then rm "$dest/scratch";fi
  (cd "$dest" && sha256sum *.keys >checks && sha256sum checks >stamp)
}
refresh_fine(){
  local dir=$1 col=$2 kind=$3 counts=$4
  local -a spans=() inputs=() parts=()
  local added=0 total=0 n i cache pending temp merger
  [[ $col =~ ^[a-zA-Z_][a-zA-Z_0-9]*$ ]] || return 2
  case "$kind" in
    groups) merger=./fold ;;
    pages) merger=./pbuild ;;
    *) return 2 ;;
  esac
  mapfile -t spans <"$counts" || return 2
  (( ${#spans[@]} == ${#ids[@]} )) || return 2
  for n in "${spans[@]}";do
    [[ $n =~ ^[1-9][0-9]{0,2}$ ]] || return 2
    (( (total+=n) <= 256 )) || return 2
  done
  mkdir -p "$dir/partial/$col/$kind" "$dir/objects" || return 2
  pending=$(mktemp -d "$dir/objects/new.XXXXXXXX") || return 2
  for i in "${!live[@]}";do
    n=${spans[i]}
    cache=$dir/partial/$col/$kind/${ids[i]}.$n
    if [[ ! -f $cache/stamp ]] || ! (cd "$cache" && sha256sum --strict --quiet -c stamp && sha256sum --strict --quiet -c checks) >&2;then
      temp=$(mktemp -d "$dir/partial/$col/$kind/new.XXXXXXXX") || return 2
      extract_one "$kind" "$col" "${live[i]}" "$n" "$temp" || return 2
      if [[ -d $cache ]];then mv "$cache" "$temp.invalid" || return 2;fi
      mv "$temp" "$cache" || return 2
      ((++added))
    fi
    parts=("$cache"/*.keys)
    (( ${#parts[@]} == n )) || return 2
    inputs+=("${parts[@]}")
  done
  "$merger" "${inputs[@]}" >"$pending/bits" || return 2
  attach_spans "$pending/bits" "${spans[@]}" >"$pending/index" || return 2
  rm "$pending/bits" || return 2
  valid_catalog "$pending/index" "$col@$kind" "${#ids[@]}" || return 2
  publish_verified "$dir" "$col@$kind" "$pending" "$added"
}
