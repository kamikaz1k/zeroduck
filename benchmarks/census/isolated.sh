#!/bin/bash
# Inside a disposable, offline Apple guest. No benchmark volume or catalog.
set -euo pipefail
export LC_ALL=C
mkdir -p /tmp/ml32
cd /tmp/ml32
if [[ $1 == prepare ]];then
    (cd /store/parquet && sha256sum --quiet -c checks)
    cp /store/parquet/{delta,zero,ingest-snappy,fold,probe,cache} .
    gcc -std=c11 -O2 -Wall -Wextra -Werror -pthread /scripts/census/bench.c -o bench
    gcc -std=c11 -O2 -Wall -Wextra -Werror -pthread /scripts/census/ice_pipe.c -o ice-pipe
    gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/census/ice_post.c -o ice-post
    gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/census/native_pipe.c -o native-pipe
    touch ready
    exit
fi
test -f ready
case "$1" in
    cache) exec ./cache ;;
    serve) test "$2" = remote; exec ./bench serve remote ;;
    ice) test "$2" = build; exec ./ice-pipe build ;;
    post) exec ./ice-post ;;
    *) exit 2 ;;
esac
