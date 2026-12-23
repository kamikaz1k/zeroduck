#!/bin/bash
# Exercise repeated grouped DISTINCT commands in the same reader. Untimed.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/scan_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(channel-{idle,wipe,punch,log,nolog,fallbacklog,tightlog,forklog,deniedlog,poison})
for exe in "${readers[@]}" channel-hitlog channel-badlog; do
  cp "/binset/$exe" "$tmp/"
done
sha256sum "$tmp"/channel-* ./duckdb >&2
mkfifo "$tmp/request"

log_setup() {
  local kind=$1 field=n
  case $kind in
    hot|wide|spike)
      if [[ $kind == spike ]]; then
        scan_setup composite-hot
        files=("${files[@]}" "${files[@]}" "${files[@]}" "${files[@]}")
        printf -v paths "'%s'," "${files[@]}"
      else
        scan_setup "composite-$kind"
        if [[ $kind == wide ]]; then field=u; fi
      fi
      args=(--by s s ne : "$field" '+#d' "${files[@]}")
      sql="SELECT '0x'||hex(s),count(DISTINCT $field) n FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB GROUP BY 1 ORDER BY n DESC;"
      rank_rows=all rank_field=2 ;;
    check-*) alternate_setup "$kind" ;;
    report-*) scan_setup "$kind" ;;
    *) return 1 ;;
  esac
  mode=$((${#args[@]}-${#files[@]}-1))
  [[ ${args[mode]} == +* ]]
}

for key in hot wide spike check-{os,agent,language,source,campaign} report-Q9-100; do
  log_setup "$key"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $sql" >"$tmp/$key"
  if ((rank_field)); then canonicalize_rank "$tmp/$key"; fi
  [[ -s $tmp/$key ]]
  echo "oracle $key $(sha256sum <"$tmp/$key" | cut -d' ' -f1) $(wc -l <"$tmp/$key")" >&2
  channel_frame "${args[@]}" >"$tmp/$key.frame"
done

cat "$tmp/check-os.frame" "$tmp/check-campaign.frame" >"$tmp/negative"
for exe in channel-hitlog channel-badlog; do
  result=0
  timeout 60 "$tmp/$exe" <"$tmp/negative" >"$tmp/out" || result=$?
  [[ $result == 2 ]] || { echo "$exe exited $result" >&2; exit 1; }
  if [[ $exe == channel-hitlog ]]; then
    [[ ! -s $tmp/out ]]
  else
    log_setup check-os
    canonicalize_rank "$tmp/out"
    cmp "$tmp/out" "$tmp/check-os" >&2
  fi
  echo "$exe stopped without acknowledgement" >&2
done

log_faults() {
  local -a fields
  read -ra fields <"/proc/$pid/stat"
  [[ ${fields[0]} == "$pid" && ${#fields[@]} -gt 18 ]]
  minor=${fields[10]}
  major=${fields[12]}
}
echo 'reader,schedule,key,step,minor,major,rss_kib,shared_kib,virtual_kib'
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/request")
  pid=$!
  exec {send}>"$tmp/request"
  sequence=(hot check-os check-agent check-source check-language check-campaign wide spike check-os hot)
  case $exe in
    channel-idle|channel-wipe|channel-punch|channel-log|channel-poison)
      sequence+=(report-Q9-100 check-os) ;;
  esac
  step=0
  for schedule in + '^'; do
    for key in "${sequence[@]}"; do
      log_setup "$key"
      args[mode]="$schedule${args[mode]:1}"
      log_faults
      m=$minor b=$major
      channel_frame "${args[@]}" >&"$send"
      channel_result >"$tmp/out" || { echo "fail $exe $schedule $key" >&2; exit 1; }
      if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
      cmp "$tmp/out" "$tmp/$key" >&2
      log_faults
      ((minor>=m && major>=b))
      read -r rss shared virtual < <(awk '
        /\.parquet/ {bad=1}
        $1=="Size:" {size+=$2; logregion=($2==520*1024)}
        $1=="Rss:" {total+=$2; if(logregion)held+=$2}
        END {if(!total || !size || bad)exit 1;print total,held+0,size}
      ' "/proc/$pid/smaps")
      echo "$exe,$schedule,$key,$step,$((minor-m)),$((major-b)),$rss,$shared,$virtual"
      ((shared<=512*1024))
      case $exe in
        channel-poison) ((shared==512*1024)) ;;
        channel-idle|channel-wipe|channel-punch|channel-nolog|channel-deniedlog|channel-fallbacklog)
          ((shared==0)) ;;
        *) ((shared>0)) ;;
      esac
      ((++step))
    done
  done
  # Send late damage and then a valid request. The latter must never run.
  log_setup hot
  channel_frame "${args[@]}" /tmp/holdout/fanout/bad-n.parquet >&"$send"
  cat "$tmp/check-campaign.frame" >&"$send"
  exec {send}>&-
  cat <&"$receive" >"$tmp/after"
  exec {receive}<&-
  result=0
  wait "$pid" || result=$?
  [[ $result == 2 && ! -s $tmp/after ]]
  echo "$exe $step matched, then stopped on damage" >&2
done
