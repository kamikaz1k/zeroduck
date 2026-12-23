#!/bin/bash
set -eu
cd /bench/join-tests
n=0 bad=0
while IFS=$'\t' read -ra fields; do
  rc=0
  timeout 8 /bench/join "${fields[@]:1}" >/tmp/actual || rc=$?
  ((n+=1))
  if [[ ${fields[0]} == ERROR ]]; then
    if [[ $rc == 2 && ! -s /tmp/actual ]]; then continue; fi
  elif [[ $rc == 0 ]] && printf '%s\n' "${fields[0]}" | cmp -s - /tmp/actual; then continue
  fi
  ((bad+=1))
  echo "$n rc=$rc ${fields[*]} got=$(head -c160 /tmp/actual)"
done <cases
echo "$n cases, $bad unexpected"
[[ $bad == 0 && $n -gt 0 ]]
for col in dk ''; do
  status=0
  /bench/join dim "$col" nn 0 fk nn 0 "" '#' fact >/tmp/actual || status=$?
  [[ $status == 2 && ! -s /tmp/actual ]]
done
status=0
/bench/join dim '' nn 0 fk nn 0 amount '#' fact >/tmp/actual || status=$?
[[ $status == 2 && ! -s /tmp/actual ]]
echo 'Empty dimension key and empty measure rejected'
