#!/bin/bash
# The standalone CLI extends the frozen external image.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
(( $# == 0 ))
{
  bash ../external/source.sh
  cat cli.hex overflow.hex list-core.hex list-links.hex
} | awk -v expected=22118 -f ../adaptive/select.awk - header.hex arena.hex
