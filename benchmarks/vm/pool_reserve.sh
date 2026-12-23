#!/bin/bash
# Compare one extent with worker-sized allocations. Never change VM policy.
set -euo pipefail
export LC_ALL=C
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf 'kernel %s\n' "$(uname -r)"
grep -E '^(MemTotal|SwapTotal|HugePages_Total|CommitLimit):' /proc/meminfo
printf 'overcommit_memory %s\n' "$(cat /proc/sys/vm/overcommit_memory)"
printf 'initial virtual limit KiB %s\n' "$(ulimit -v)"
for exe in channel-{bulk,bulkhit,maperr,quaderr,pool,hitpool,unwind,partial}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe" >&2
done
# Report the kernel errno. In particular, distinguish a failed allocation
# from a reader that never attempted to use its worker scratch.
for exe in channel-maperr channel-quaderr; do
  status=0
  "$tmp/$exe" </dev/null >"$tmp/out" || status=$?
  echo "$exe mmap errno $status"
  [[ ! -s $tmp/out ]]
  [[ $status == 0 || $status == 12 ]]
done
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
ORIGINAL=$PWD/hits
alternate_setup check-original
channel_frame "${args[@]}" >"$tmp/req"
for exe in channel-bulkhit channel-hitpool; do
  status=0
  timeout 30 "$tmp/$exe" <"$tmp/req" >"$tmp/out" || status=$?
  echo "$exe checkout status $status output bytes $(wc -c <"$tmp/out")"
  if [[ $exe == channel-hitpool ]]; then
    [[ $status == 2 && ! -s $tmp/out ]]
  else
    [[ $status == 0 && -s $tmp/out || $status == 2 && ! -s $tmp/out ]]
  fi
done
# The address limit allows several slots but prevents all eight.
# Changing the rollback length to zero must stop before the first request.
for exe in channel-pool channel-partial channel-unwind; do
  status=0
  (ulimit -v 4194304; exec "$tmp/$exe" </dev/null) >"$tmp/out" || status=$?
  echo "$exe startup at 4 GiB status $status"
  [[ ! -s $tmp/out ]]
  if [[ $exe == channel-unwind ]]; then [[ $status == 2 ]]; else [[ $status == 0 ]]; fi
done
