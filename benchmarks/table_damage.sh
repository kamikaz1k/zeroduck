#!/bin/bash
set -eu
cd /bench/query-tests
rejected=0 accepted=0 failures=0
while read -r corrupt key op value measure path; do
  status=0
  result=$(timeout 2 "${ENGINE:-/bench/table}" "$key" "$op" "$value" "$measure" @ "$path" 2>/dev/null) || status=$?
  if [[ $status == 2 && -z $result ]]; then
    ((rejected+=1))
  elif [[ $corrupt == 0 && $status == 0 && -n $result ]]; then
    ((accepted+=1))
  else
    echo "$path status=$status expected_rejection=$corrupt"
    ((failures+=1))
  fi
done <damage/cases
echo "Damage probes: $rejected rejected, $accepted accepted mutations, $failures unexpected outcomes"
[[ $failures == 0 ]]
