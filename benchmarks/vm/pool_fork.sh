#!/bin/bash
# Keep the original failure and distinguish a mapping refusal from a fork refusal.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkfifo "$tmp/in"
readers=(channel-{hard,splitreset,fourpool,reset,poolnowipe,poolnohide,forktrace})
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/channel-* ./duckdb >&2
for k in original prefix; do
  alternate_setup "check-$k"
  channel_frame "${args[@]}" >"$tmp/$k.frame"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/$k"
  [[ $(wc -l <"$tmp/$k") == 1 ]]
  printf '.\n' >>"$tmp/$k"
done
printf 'kernel %s physical %s KiB swap %s KiB overcommit %s page %s B\n' \
  "$(uname -r)" "$(awk '/MemTotal:/{print $2}' /proc/meminfo)" \
  "$(awk '/SwapTotal:/{print $2}' /proc/meminfo)" "$(cat /proc/sys/vm/overcommit_memory)" \
  "$(getconf PAGESIZE)"

# Wait until the reader replies to a request that uses VM sharing.
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/in" 2>"$tmp/trace")
  pid=$!
  exec {send}>"$tmp/in"
  cat "$tmp/original.frame" >&"$send"
  channel_result >"$tmp/out"
  printf '.\n' >>"$tmp/out"
  cmp "$tmp/original" "$tmp/out" >&2
  read -r total largest hidden cleared < <(awk '
    $1=="Size:" {s=$2; total+=s}
    $1=="VmFlags:" {
      accounted=0
      for(i=2;i<=NF;i++) {
        if($i=="ac") accounted=1
        if($i=="dc") dc+=s
        if($i=="wf") wf+=s
      }
      if(accounted && s>max) max=s
    }
    END {if(!total||!max)exit 1;print total,max,dc+0,wf+0}
  ' "/proc/$pid/smaps")
  cat "$tmp/prefix.frame" >&"$send"
  exec {send}>&-
  cat <&"$receive" >"$tmp/out"
  rc=0
  wait "$pid" || rc=$?
  exec {receive}<&-
  printf '%-23s KiB total %8d largest charged %8d dontfork %8d wipeonfork %4d prefix exit %d\n' \
    "$exe" "$total" "$largest" "$hidden" "$cleared" "$rc"
  case $exe in
    channel-hard) baseline=$total ;;
    channel-fourpool) ((total-baseline==4*656*1024)) ;;
    channel-reset)
      ((total-baseline==8*656*1024 && hidden==8*656*1024 && cleared*1024==$(getconf PAGESIZE))) ;;
    channel-poolno*) ((total==baseline && hidden==0)) ;;
    channel-splitreset|channel-forktrace) ((total-baseline==8*656*1024 && hidden==0)) ;;
  esac
  if [[ $rc == 0 ]]; then
    cmp "$tmp/prefix" "$tmp/out" >&2
    [[ ! -s $tmp/trace ]]
  else
    [[ $rc == 2 && ! -s $tmp/out ]]
    if [[ $exe == channel-forktrace ]]; then
      # Trace records are 192 B apart. Keep only errno and syscall number.
      [[ $(wc -c <"$tmp/trace") == 384 ]]
      errno=$(od -An -N8 -td8 "$tmp/trace" | tr -d ' ')
      call=$(od -An -j64 -N8 -tu8 "$tmp/trace" | tr -d ' ')
      echo "first failing syscall $call return $errno"
      [[ $call == 220 && $errno == -12 ]]
    else
      [[ $exe == channel-splitreset ]]
    fi
  fi
  if [[ $exe == channel-splitreset ]]; then split=$rc; fi
  if [[ $exe == channel-forktrace ]]; then [[ $rc == "$split" ]]; fi
done
echo 'Both VM modes and both injected advice failures verified'
