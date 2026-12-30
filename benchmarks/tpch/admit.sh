#!/bin/bash
# Freeze the exact benchmark input at staging time. Each digest covers
# sha256sum output for ordered Parquet files and the corresponding index.
# This is a reproducibility check for immutable, local test copies only.
set -euo pipefail
export LC_ALL=C
check() {
    local pin=$1 expected=$2 actual
    shift 2
    actual=$(sha256sum -- "$@" | sha256sum)
    [[ ${actual%% *} == "$expected" ]] || { echo "Data or pack changed for $pin" >&2; return 1; }
}
check sf1-v001 72d2d69e3a9b8691afc8152039273a3580ab55ca5293468fe327aa7a3bdd508c sf1/*.parquet sf1/index.zdt
check wide0001 0250e68a866b5c470504e46e31f3e6ec928180568b03f778867bf1ba063ecd96 wide/*.parquet wide/index.zdt
check win-v001 59cba99044a9ed80672cdef1f8cf461181e540dd7688e8250533dafcec636f3c window/*.parquet window/index.zdp
echo "All three ordered file lists and their indexes matched the local fixtures" >&2
