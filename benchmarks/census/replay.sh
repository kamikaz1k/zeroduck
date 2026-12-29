#!/bin/bash
# Run from the repository root after the initial builder checks. One trace
# per process. Never replace a saved result. Use the two phases separately
# to retain the original order relative to the network experiments.
set -euo pipefail
python=${PYTHON:-.venv/bin/python}
measure(){ "$python" benchmarks/census/writer.py "$@"; }
case "${1:-}" in
  first)
    measure 01-bulk bulk 4 0 1
    measure 02-gb gigabyte 4 0 1
    measure 03-quarter quarter 4 0 1
    measure 04-one one 4 0 1
    measure 05-ram-one one 4 0 1 --memory
    measure 06-ram-quarter quarter 4 0 1 --memory
    measure 07-ram-gb gigabyte 4 0 1 --memory
    measure 08-ram-single gigabyte 1 0 1 --memory
    measure 09-ram-solo quarter 1 0 1 --memory
    measure 10-ram100 gigabyte 4 100 4 --memory
    measure 11-ram2000 gigabyte 4 2000 8 --memory
    measure 12-ram500 gigabyte 4 500 8 --memory
    measure 13-ram1000 gigabyte 4 1000 8 --memory
    ;;
  repeat)
    measure 14-repeat-gb gigabyte 4 0 1 --memory
    measure 15-repeat-bulk bulk 4 0 1
    measure 16-job-2 gigabyte 4 0 8 --memory --period-ms 2000
    measure 17-match-152 gigabyte 4 152 8 --memory
    measure 18-job-5 gigabyte 4 0 8 --memory --period-ms 5000
    measure 19-match-380 gigabyte 4 380 8 --memory
    measure 20-job-10 gigabyte 4 0 8 --memory --period-ms 10000
    measure 21-repeat-100 gigabyte 4 100 8 --memory
    measure 22-repeat-500 gigabyte 4 500 8 --memory
    ;;
  large)
    measure 23-ram250 gigabyte 4 250 8 --memory
    measure 24-bulk30 bulk 4 0 4 --disk --period-ms 30000
    measure 25-bulk10 bulk 4 0 4 --disk --period-ms 10000
    ;;
  *) echo 'Choose first, repeat or large' >&2; exit 2 ;;
esac
