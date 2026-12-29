#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p .build/{ml32,vm-input/ml32}
for name in build probe delta ingest bound groups segments fold grouped capped cut pbuild paged one cut-one keys; do
  file=engine/index/$name.hex
  if [[ $name != build && $name != probe && $name != delta && $name != ingest ]]; then
    file=.build/ml32/$name.hex
    case "$name" in
      cut|pbuild|paged|one|cut-one|keys) bash engine/index/page-source.sh "$name" >"$file" ;;
      *) bash engine/index/source.sh "$name" >"$file" ;;
    esac
  fi
  .tools/zero pack --file "$file" --out ".build/vm-input/ml32/$name" --executable
done
cp engine/index/{catalog,snapshot,fine}.sh .build/vm-input/ml32/
mkdir -p .build/vm-input/census
.tools/zero pack --file engine/index/cache.hex --out .build/vm-input/census/cache --executable
