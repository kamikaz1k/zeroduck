#!/bin/bash
set -euo pipefail
cd /bench/query-tests
echo 'writer,variant,control_exit,current_exit,selected_rows'
for writer in arrow duck; do
  for variant in schema chunk group meta all explicit ordered; do
    file="order-$writer-$variant.parquet"
    args=(--and s ne : k ge 3 v @ "$file")
    rc=0
    /bench/v30 "${args[@]}" >/tmp/before || rc=$?
    [[ $rc == 2 && ! -s /tmp/before ]]
    /bench/table "${args[@]}" >/tmp/after
    [[ $(cat /tmp/after) == 2079,1895765,1916,-2396,4381,1895765/1916 ]]
    echo "$writer,$variant,$rc,0,2079"
  done
done
