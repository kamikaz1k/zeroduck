#!/bin/bash
# Use the project's wait4 timer. Guest log files have one fixed-size row.
set -euo pipefail
d=$(mktemp -d /tmp/zd-remote.XXXXXXXX)
trap 'rm -f "$d/stat"; rmdir "$d"' EXIT
rc=0
/tmp/zd-remote-meter "$d/stat" "$@" || rc=$?
if [[ -f $d/stat ]]; then printf 'usage ' >&2; cat "$d/stat" >&2; fi
exit "$rc"
