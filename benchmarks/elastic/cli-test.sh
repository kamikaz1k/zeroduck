#!/usr/bin/env bash
# Run from the project root after prepare.py. Only the private R2 harness
# needs the bucket. All three invocations are read-only on R2.
set -euo pipefail
umask 077
: "${ZERODUCK_R2_BUCKET:?Set the private test bucket}"
source benchmarks/elastic/env.sh
run=$(mktemp -d .build/elastic/cli.XXXXXXXX)
echo "$run"
query=(./zeroduck --r2-pin .build/elastic/samples/first/pin --readers 2 --batch-files 2 --compress-partials --index-window 6 --stats -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1')
"${query[@]}" > "$run/direct.csv" 2> "$run/direct.json"
"${query[@]}" --checkpoint-dir "$run/job" > "$run/new.csv" 2> "$run/new.json"
cmp "$run/direct.csv" "$run/new.csv"
printf "42,48\n" | cmp - "$run/new.csv"
./zeroduck --resume-job "$run/job" --stats > "$run/again.csv" 2> "$run/again.json"
cmp "$run/new.csv" "$run/again.csv"
python3 -B -S - "$run" <<'PY'
import json,sys,pathlib
d=pathlib.Path(sys.argv[1])
x,a,b=[json.loads((d/(name+'.json')).read_bytes()) for name in ('direct','new','again')]
assert x["handoff"]=="direct" and x["epoch"]==0 and not x["local_io"]
assert a["handoff"]==b["handoff"]=="disk" and a["local_io"]["part"]["puts"]==6
assert all(t["network"]["puts"]==0 and set(t["traffic"])<={"data","index"} for t in (x,a,b))
assert x["network"]["total"]==a["network"]["total"] and x["pipe_body_bytes"]==a["pipe_body_bytes"]
assert a["answer"]==b["answer"] and a["tasks"]==b["restored"]==6 and a['partial_sha']==b['partial_sha']
assert len(a["boot_ns"])==2 and not b["boot_ns"] and b["local_io"]["job"]["gets"]>=1
assert a["index_window"]==b["index_window"]==6
assert b["launched"]==0 and b["network"]['data']==b["network"]["puts"]==0
print('Direct SQL, attached disk and restart all matched 42,48 with no R2 writes')
for t in x,a,b:print(t['handoff'],'batches run',t['launched'],'reused',t['restored'],'data bytes',t['network']['data'],'total bytes',t['network']['total'])
PY
df -h .
