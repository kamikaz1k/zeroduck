#!/bin/bash
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/{delta,ingest} .
chmod +x delta ingest
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for program in delta ingest;do
input=/inputs/ml32/directory
if [[ $program == ingest ]];then input=/inputs/ml32/ingest-test;fi
timeout 30 ./"$program" <"$input/requests" >"$tmp/actual"
(cd "$tmp" && sha256sum --quiet -c "$input/expected")
for case in "$input"/bad*;do
  status=0
  timeout 3 ./"$program" <"$case" >"$tmp/partial" || status=$?
  [[ $status == 2 ]] || { echo "expected rejection $case, got $status";exit 2; }
  if [[ $program == ingest ]];then test ! -s "$tmp/partial";fi
done
echo "verified $program frames"
done
