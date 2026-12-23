#!/bin/bash
# One private reader and one DuckDB CLI for the entire direction.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
source /scripts/vm/clock.sh
reader=$1 side=$2 rounds=$3
shift 3
[[ $reader =~ ^channel-[a-z0-9-]+$ && $side =~ ^[ab]$ && $rounds =~ ^[1-9][0-9]*$ ]]
sample=
if [[ ${1-} == --sample ]]; then
  sample=$2 cli=$3
  shift 3
  [[ $cli =~ ^[a-zA-Z0-9-]+$ && $cli != channel-* && $cli != table && $rounds == 12 ]]
  source /scripts/vm/sample_cases.sh
  sample_files "$sample"
  cases=("$@")
  ((${#cases[@]}==14))
fi
((rounds%4==0 && $#>0))
queries=("$@")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
[[ $(getconf PAGESIZE) == 4096 ]]
cp "/binset/$reader" "$tmp/"
sha256sum ./duckdb "$tmp/$reader" >&2
if [[ -n $sample ]]; then
  cp /binset/v47 "$tmp/table"
  cp "/binset/$cli" "$tmp/$cli"
  sha256sum "$tmp/table" "$tmp/$cli" >"$tmp/checks"
  # Keep errexit active inside the oracle, including on a bad cutoff.
  reader="$cli" sample_references 2>>"$tmp/checks"
fi
mkfifo "$tmp/request"
clock_start

connected_open() {
  local engine=$1 stamp0
  clock_now
  stamp0=$stamp
  if [[ $engine == duck ]];then
    coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader 2>&1; }
    input=${DB[1]} output=${DB[0]} db=$DB_PID
  else
    exec {receive}< <(exec "$tmp/$reader" <"$tmp/request")
    job=$!
    exec {send}>"$tmp/request"
  fi
  clock_now
  echo "open $engine $((stamp-stamp0))" >&2
}

connected_close() {
  local engine=$1 stamp0
  clock_now
  stamp0=$stamp
  if [[ $engine == duck ]]; then
    printf '.quit\n' >&"$input"
    wait "$db"
  else
    exec {send}>&-
    wait "$job"
    exec {receive}<&-
  fi
  clock_now
  echo "close $engine $((stamp-stamp0))" >&2
}

# Close in reverse order, so the process launched second cannot hold
# the request pipe of the process launched first open across wait.
engines=("$reader" duck)
if [[ $side == b ]];then engines=(duck "$reader");fi
connected_open "${engines[0]}"
connected_open "${engines[1]}"
clock_now
config=$stamp
printf "SET threads=8; SELECT current_setting('threads');\n" >&"$input"
read -r -t 120 reply <&"$output"
[[ $reply == 8 ]]
clock_now
echo "threads $reply $((stamp-config))" >&2

connected_usage() {
  local name value metric
  local -a fields
  cpu= kernel= bytes=0
  while read -r name value; do
    case $name in
      usage_usec) cpu=$value ;;
      system_usec) kernel=$value ;;
    esac
  done </sys/fs/cgroup/cpu.stat
  while read -ra fields; do
    for metric in "${fields[@]}";do
      if [[ $metric == rbytes=* ]];then bytes=$((bytes+${metric#rbytes=}));fi
    done
  done </sys/fs/cgroup/io.stat
  [[ $cpu =~ ^[0-9]+$ && $kernel =~ ^[0-9]+$ ]]
}

# setup() uses "key" for the column on Q37 and Q38. Keep that variable
# private so it cannot overwrite the caller's case identifier.
connected_setup() {
  local key
  if [[ -n $sample ]]; then sample_setup "$1"
  elif [[ $1 == check-* ]]; then alternate_setup "$1"
  else scan_setup "$1";fi
}

echo 'round,seat,engine,case,us,cpu_us,kernel_us,read_bytes,reader_rss_kib,duck_rss_kib'
# The first seat is A on warmup, then A B B A. Across each cycle of
# four rounds every ordered transition between rounds occurs once.
for ((r=0;r<=rounds;r++));do
  first=0
  if ((r%4==2 || r%4==3)); then first=1;fi
  for seat in 0 1;do
    engine=${engines[first^seat]}
    for key in "${queries[@]}"; do
      [[ $key =~ ^[a-zA-Z0-9_-]+$ ]]
      connected_setup "$key"
      if [[ $engine != duck ]]; then channel_size "${args[@]}"; fi
      connected_usage
      c=$cpu s=$kernel b=$bytes
      clock_now
      start=$stamp
      if [[ $engine == duck ]];then
        printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
        read -r -t 120 reply <&"$output"
        [[ $reply == DONE ]] || { echo "$reply" >&2;exit 1; }
      else
        channel_request "${args[@]}" >&"$send"
        channel_result >"$tmp/actual" || { echo "Failed $side $r $engine $key" >&2;exit 1; }
      fi
      clock_now
      elapsed=$((stamp-start))
      ((elapsed>0))
      connected_usage
      read -r vm reader_rss rest <"/proc/$job/statm"
      read -r vm duck_rss rest <"/proc/$db/statm"
      if [[ -n $sample ]]; then
        sample_result "$key" "$tmp/actual" 2>>"$tmp/checks"
        cmp "$tmp/oracle-$key" "$tmp/actual" >&2
      elif ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
      if ((r==0 && seat==0)); then
        cp "$tmp/actual" "$tmp/ref-$key"
        echo "$key $(sha256sum <"$tmp/actual")" >&2
      else
        cmp "$tmp/ref-$key" "$tmp/actual" >&2 || { echo "Mismatch $side $r $engine $key" >&2;exit 1; }
      fi
      echo "$r,$seat,$engine,$key,$elapsed,$((cpu-c)),$((kernel-s)),$((bytes-b)),$((reader_rss*4)),$((duck_rss*4))"
    done
  done
done
connected_close "${engines[1]}"
connected_close "${engines[0]}"
clock_stop
if [[ -n $sample ]]; then
  echo SAMPLE >&2
  cat "$tmp/checks" >&2
fi
