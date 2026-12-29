#!/bin/bash
set -euo pipefail
export LC_ALL=C
cd /tmp/ml32
layout=$1 split=$2 cpus=$3 passes=$4 cap=$5 mode=$6 projection=$7 seed=$8
[[ $layout =~ ^(u1|u32|u128|m32)$ && $split =~ ^(dev|hold)$ && $cpus =~ ^(1|4|8)$ ]]
flags=()
case ${9:-external} in
  external) ;;
  paged)
    [[ $layout == u32 ]]
    flags+=(-DBOUND -DGROUPED -DPAGED)
    cp /inputs/ml32/paged .
    sha256sum paged "$layout.zdi.zdp" >&2
    sha256sum --quiet -c /inputs/ml32/audit/g256/u32.page.sha256
    ;;
  bound) flags+=(-DBOUND); sha256sum bound >&2 ;;
  grouped|capped|matched)
    [[ $layout != m32 ]]
    if [[ $9 == matched ]];then
      flags+=(-DROWS)
      test "$(sha256sum g256.zdi|cut -d' ' -f1)" = "$(cut -d' ' -f1 /inputs/ml32/audit/g256/index.sha256)"
      export GROUP_ROWS
      GROUP_ROWS=$(cat /inputs/ml32/audit/g256/rows)
      sha256sum g256.zdi /inputs/ml32/audit/g256/rows >&2
    fi
    if [[ $9 == capped || $9 == matched ]];then
      flags+=(-DCAPPED); cp /inputs/ml32/capped .; sha256sum capped >&2
    fi
    flags+=(-DBOUND -DGROUPED)
    sha256sum grouped "$layout.zdi.zdg" >&2
    test "$(sha256sum "$layout.zdi.zdg"|cut -d' ' -f1)" = "$(cut -d' ' -f1 /inputs/ml32/audit/g256/"$layout".sha256)"
    ;;
  groups)
    [[ $layout != m32 ]]
    flags+=(-DGROUPS); sha256sum groups g256.zdi >&2
    test "$(sha256sum g256.zdi|cut -d' ' -f1)" = "$(cut -d' ' -f1 /inputs/ml32/audit/g256/index.sha256)"
    ;;
  *) exit 2 ;;
esac
gcc -std=c11 -O2 -Wall -Wextra -Werror "${flags[@]}" /scripts/movielens/runner.c -o runner
sha256sum zero ./build ./probe ./runner /store/parquet/duckdb "$layout.zdi" "$split.tsv" >&2
test "$(sha256sum "$layout.zdi"|cut -d' ' -f1)" = "$(cut -d' ' -f1 /inputs/ml32/audit/"$layout"/index.sha256)"
# Validate generation membership before opening the pinned snapshot for the run.
grep "  $layout/" inputs.sha256 | sha256sum --quiet -c -
exec taskset -c "0-$((cpus-1))" ./runner "$split.tsv" "$layout.zdi" "$cpus" "$passes" "$cap" "$mode" "$projection" "$seed" "$layout"/*.parquet
