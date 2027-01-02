#!/bin/bash
# Only select literal ZeroLang words. A stale byte, length, location or
# duplicate patch fails the build. Positions include the ELF header.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
edits=(group-hooks.hex hash.hex join-hooks.hex)
case ${1:-} in
  "") ;;
  --general) edits+=(general.hex) ;;
  --shared) edits+=(shared.hex) ;;
  --tiny-shared) edits+=(tiny.hex shared.hex) ;;
  --tiny) edits+=(tiny.hex) ;;
  --tiny-general) edits+=(tiny.hex general.hex) ;;
  *) exit 2 ;;
esac
(( $# <= 1 ))
{
  bash ../join/source.sh --sparse
  cat group.hex
  sed -n '/^; w48\./,/^; w68\./p' ../stream/manifest.hex
  cat retry.hex
  sed -n '/^; w176\./,$p' ../stream/groups.hex
  cat ../stream/{scratch,merge,finish,output}.hex
  cat build.hex partials.hex merge.hex wide.hex budget.hex
} | awk -v expected=19804 -f select.awk - "${edits[@]}"
