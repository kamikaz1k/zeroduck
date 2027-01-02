#!/bin/bash
# No file-list parsing, rewriting, SQL binding or merging in the launcher.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
manifest=$1
sql=$2
groups=$3
quota=$4
scratch=$5
stats=$6
fail() { echo "$1" >&2; exit 2; }
[[ $groups =~ ^[0-9]+$ && $quota =~ ^[0-9]+$ ]] || fail 'Use decimal group and scratch limits.'
if [[ $manifest != - ]]; then
    [[ $manifest == /* ]] || manifest=$PWD/$manifest
    [[ -f $manifest && -r $manifest ]] || fail 'Cannot read the file list.'
    base=$(cd "$(dirname "$manifest")" && pwd -P)
else
    base=$(pwd -P)
fi
if [[ -n $scratch ]]; then
    [[ $scratch == /* ]] || scratch=$PWD/$scratch
    [[ -d $scratch ]] || fail 'The scratch directory must exist.'
    scratch=$(cd "$scratch" && pwd -P)
fi
bash "$root/engine/sql/stream/build.sh" --if-needed
bin=$root/.build/zeroduck-stream-wide
if [[ $manifest != - ]]; then exec <"$manifest"; fi
if [[ $(uname -sm) == 'Linux aarch64' ]]; then
    cd "$base"
    command=("$bin")
    scratch=${scratch:-/tmp}
else
    [[ $base != *:* && $scratch != *:* && $bin != *:* ]] || fail 'Container paths cannot contain a colon.'
    mounts=(-v "$base:/data:ro" -v "$bin:/reader:ro" -w /data)
    if [[ -n $scratch ]]; then
        mounts+=(-v "$scratch:/scratch:rw")
        scratch=/scratch
    else
        scratch=/tmp
    fi
    flags=(--rm -i --platform linux/arm64 --network none --cap-drop ALL --user 65534:65534)
    runtime=${ZERODUCK_STREAM_RUNTIME:-}
    if [[ -z $runtime ]]; then
        runtime=docker
        if [[ $(uname -s) == Darwin ]] && command -v container >/dev/null &&
            container image inspect rust:1.90-slim-bookworm </dev/null >/dev/null 2>&1; then
            runtime=apple
        fi
    fi
    case $runtime in
    apple)
        command=(container run --progress none --cpus 1 --memory 2g) ;;
    docker)
        command=(docker run --read-only --security-opt=no-new-privileges)
        if [[ $scratch == /tmp ]]; then
            mounts+=(--mount type=volume,destination=/tmp)
        fi ;;
    *) fail 'ZERODUCK_STREAM_RUNTIME must be apple or docker.' ;;
    esac
    command+=("${flags[@]}" "${mounts[@]}" rust:1.90-slim-bookworm /reader)
fi
command+=(--sql "$sql" "$groups" "$quota" "$scratch")
if (( stats )); then command+=(1); fi
# Native callers must be able to cancel the actual reader by PID, even
# when it is blocked on stdin. No intermediate shell owns that PID.
if [[ ${command[0]} == "$bin" ]]; then exec "${command[@]}"; fi
"${command[@]}" && exit 0
status=$?
if (( status == 2 )); then
    echo 'Stream rejected. Check SQL, counted paths, input schemas, group budget and local scratch space.' >&2
fi
exit "$status"
