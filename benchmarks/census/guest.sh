#!/bin/bash
# Same pinned ARM64 readers as the private MovieLens study.
set -euo pipefail
if [[ $1 == tools ]];then
    mkdir -p /tmp/ml32
    cd /tmp/ml32
    for pair in /binset/sql-compact:zero /inputs/ml32/keys:keybuild /inputs/ml32/delta:delta /inputs/ml32/ingest:ingest;do
        if [[ ! -e ${pair#*:} ]];then cp "${pair%:*}" "${pair#*:}"; fi
        cmp "${pair%:*}" "${pair#*:}"
        test -x "${pair#*:}"
    done
fi
cd /tmp/ml32
store=/store/parquet/census
input=/inputs/census
mkdir -p "$store"
test "$(sha256sum zero | cut -d' ' -f1)" = 16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63
test "$(sha256sum /store/parquet/duckdb | cut -d' ' -f1)" = d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627
test "$(sha256sum delta | cut -d' ' -f1)" = 14cc79c2e681567ead12ca968a59aceaf414bbbc4d7c57ed6c8fe0f3a2a25dfa
test "$(sha256sum ingest | cut -d' ' -f1)" = c73438a32d7e7ce6914015794f3b6ce870bf4c89933006e68bc963d6f00997a7
stage_keys(){
    local path=$input/frames
    if [[ ${2-} == dictionary ]];then
      path=$input/dict-frames
      export CENSUS_DICTIONARY=1
      test "$(df -B1 --output=avail /store | tail -1)" -gt 1500000000
    else
      test "$(df -B1 --output=avail /store | tail -1)" -gt 10500000000
    fi
    CENSUS_CACHE=$(mktemp "$store/keys-XXXXXXXX")
    export CENSUS_CACHE
    trap 'unlink "$CENSUS_CACHE"' EXIT
    cp "$path" "$CENSUS_CACHE"
    test "$(sha256sum "$CENSUS_CACHE" | cut -d' ' -f1)" = "$1"
}
unset CENSUS_CACHE CENSUS_PERIOD_MS CENSUS_DICTIONARY
case "$1" in
  tools) sha256sum zero /store/parquet/duckdb keybuild delta ingest ;;
  compressed)
    test "$(sha256sum "$input/ingest-snappy" | cut -d' ' -f1)" = fd9e5aa27a54da95593d9ca7f377acc34ddb2bc252a0b07fc91f9d31654c3d77
    if [[ ! -e ingest-snappy ]];then cp "$input/ingest-snappy" ingest-snappy; fi
    cmp "$input/ingest-snappy" ingest-snappy
    test -x ingest-snappy
    ;;
  compile)
    gcc -std=c11 -O2 -Wall -Wextra -Werror -pthread /scripts/census/bench.c -o "$store/bench.new"
    mv "$store/bench.new" "$store/bench"
    sha256sum "$store/bench"
    ;;
  native-compile)
    gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/census/native_pipe.c -o native-pipe.new
    mv native-pipe.new native-pipe
    sha256sum native-pipe
    ;;
  ice-compile)
    gcc -std=c11 -O2 -Wall -Wextra -Werror -pthread /scripts/census/ice_pipe.c -o "$store/ice-pipe.new"
    mv "$store/ice-pipe.new" "$store/ice-pipe"
    sha256sum "$store/ice-pipe"
    ;;
  post-compile)
    for tool in fold probe; do
        if [[ ! -e $tool ]];then cp "/inputs/ml32/$tool" "$tool"; fi
        cmp "/inputs/ml32/$tool" "$tool"
    done
    gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/census/ice_post.c -o "$store/ice-post.new"
    mv "$store/ice-post.new" "$store/ice-post"
    sha256sum "$store/ice-post"
    ;;
  post)
    test "$(sha256sum fold | cut -d' ' -f1)" = e3fd617b97721b5fb8fb980b3ba6fb9f61110da4d43fdd2d3ee658b38599de8b
    test "$(sha256sum probe | cut -d' ' -f1)" = 161bb1069c8ac88f95dc42588aadcb2d37d04d29c7086ada14e88759f9207f19
    exec "$store/ice-post"
    ;;
  cache)
    test "$(sha256sum "$input/cache" | cut -d' ' -f1)" = 02f08a083e5e2ced57c42ea004ba0880dfd3bff6165450896291527f1d313a63
    exec "$input/cache"
    ;;
  ice)
    test "$(sha256sum ingest-snappy | cut -d' ' -f1)" = fd9e5aa27a54da95593d9ca7f377acc34ddb2bc252a0b07fc91f9d31654c3d77
    exec "$store/ice-pipe" "$2"
    ;;
  stage)
    test "$(df -B1 --output=avail /store | tail -1)" -gt 9500000000
    mkdir -p "$store/data"
    cp "$input"/data/*.parquet "$store/data/"
    cd "$store"
    sha256sum --quiet -c "$input/data.list"
    du -sh data
    ;;
  writer)
    if [[ "${7:-cold}" == memory ]]; then export WARM_INPUT=1; else unset WARM_INPUT; fi
    if [[ "${7:-cold}" == disk ]]; then stage_keys "$8"; fi
    if [[ "${9:-0}" != 0 ]]; then export CENSUS_PERIOD_MS=$9; fi
    "$store/bench" "${@:1:5}"
    if [[ "$5" == 0 ]];then
        test "$(sha256sum "$store/writing" |cut -d' ' -f1)" = "$(cat "$input/vector.sha")"
        if [[ ! -e "$store/vectors" ]];then
            mv "$store/writing" "$store/vectors"
        else
            cmp "$store/writing" "$store/vectors"
        fi
    else
        cmp -i "$6" "$store/writing" "$store/vectors"
    fi
    ;;
  serve)
    if [[ -e ingest-snappy ]];then
        test "$(sha256sum ingest-snappy | cut -d' ' -f1)" = fd9e5aa27a54da95593d9ca7f377acc34ddb2bc252a0b07fc91f9d31654c3d77
    fi
    test "$(sha256sum keybuild | cut -d' ' -f1)" = 2dd428f1ff39217ed70400e2d290afefbd4347fd069f877d763a5aaf10604a98
    if [[ ${3-} == cache ]];then
      stage_keys "$4" "${5-}"
      "$store/bench" serve "$2"
    else
      exec "$store/bench" "$@"
    fi
    ;;
  vectors)
    test "$(sha256sum "$store/vectors" |cut -d' ' -f1)" = "$(cat "$input/vector.sha")"
    cat "$store/vectors"
    ;;
  *) exit 2;;
esac
