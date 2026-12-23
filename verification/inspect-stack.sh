#!/bin/bash
# Optional. Feed this script to bash in the existing Apple Linux guest.
# Only the session reader waits at stdin before requiring a query.
set -euo pipefail
uname -srvmp
image=/binset/channel-idle
expected=94651f83b7773eab6d4abc64cbafa46ea62137b1ac53ee171137518b34c5cbd0
printf '%s  %s\n' "$expected" "$image" | sha256sum -c -
coproc exec "$image"
pid=$COPROC_PID
send=${COPROC[1]}
for _ in {1..50}; do
    if [[ $(readlink "/proc/$pid/exe") == "$image" ]]; then break; fi
    sleep 0.02
done
[[ $(readlink "/proc/$pid/exe") == "$image" ]]
sha256sum "/proc/$pid/exe"
awk -v image="$image" '
    $NF == image { print $2, $NF; text++ }
    $NF == "[stack]" { print $2, $NF; stacks++; if ($2 != "rw-p") bad++ }
    END { if (!text || stacks != 1 || bad) exit 1 }
' "/proc/$pid/maps"
exec {send}>&-
wait "$pid"
