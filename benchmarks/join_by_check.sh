#!/bin/bash
set -eu
cd /bench/join-tests
n=0 bad=0
while IFS=$'\t' read -ra fields; do
  rc=0
  timeout 15 /bench/join-by "${fields[@]:1}" >/tmp/actual || rc=$?
  ((n+=1))
  if [[ ${fields[0]} == ERROR ]]; then
    if [[ $rc == 2 && ! -s /tmp/actual ]]; then continue; fi
  elif [[ $rc == 0 ]] && cmp -s "by/${fields[0]}" /tmp/actual; then continue
  fi
  ((bad+=1))
  echo "$n rc=$rc ${fields[*]} got=$(head -c160 /tmp/actual)"
done <by/cases
echo "$n grouped cases, $bad unexpected"
[[ $bad == 0 && $n -gt 0 ]]
