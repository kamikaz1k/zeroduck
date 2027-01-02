#!/bin/bash
# Transport only. The ZeroLang reader parses the actual SQL and owns CSV.
prompt_help() {
  printf '%s\n' \
    'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;' \
    'SELECT count(DISTINCT region) FROM t;' \
    "SELECT '0x' || hex(region), count(*) n FROM t WHERE region <> '' GROUP BY region ORDER BY n DESC LIMIT 5;" \
    'SELECT count(*), sum(f.amount) FROM t f JOIN t b ON f.customer_id = b.customer_id;' \
    'With --dimension examples/customer_segments.parquet, try' \
    'SELECT d.segment_id, count(*), sum(t.amount) FROM t JOIN d USING (customer_id) GROUP BY 1 ORDER BY 1;' \
    'One read-only SELECT. Includes integer aggregate inner joins, counts and ranked groups.' \
    'Output        CSV without headers, NULL for missing values' \
    'Commands      .help  .quit  .exit   /   one statement per line'
}

prompt_error() {
  echo 'Query rejected. Check the supported SQL, column names, types, limits and input files. Try .help.'
}

statement() {
  # Preserve the statement byte for byte. Only the native parser handles
  # punctuation, optional terminators and rejection of multiple statements.
  sql=$1
  [[ -n $sql ]]
}

# The launcher sources the helpers for --sql. The loop itself runs beside
# the reader, so the Docker container starts only once in an interactive run.
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then return 0; fi
set -eu
export LC_ALL=C
standalone=0
if [[ $1 == --native ]]; then standalone=1; shift; fi
reader=$1
dimension=$2
shift 2
if (( standalone )); then
  binding=(--)
  if [[ -n $dimension ]]; then binding=(--dimension "$dimension" --); fi
else
  binding=('' "$dimension")
fi
tty=0
status=0
options=(-r)
if [[ -t 0 && -t 1 ]]; then
  tty=1
  unset HISTFILE
  options+=(-e -p 'zeroduck> ')
  printf 'ZeroDuck   /   t spans %d Parquet file(s)   /   trusted inputs only\n' "$#"
  if [[ -n $dimension ]]; then printf 'd is bound to one dimension file.\n'; fi
  prompt_help
fi
while :; do
  line=
  IFS= read "${options[@]}" line || [[ -n $line ]] || break
  line=${line%$'\r'}
  [[ $line == *[![:space:]]* ]] || continue
  case "$line" in
    .quit|.exit|'\q') break ;;
    .help) prompt_help; continue ;;
  esac
  if (( tty )); then history -s "$line"; fi
  if statement "$line"; then
    # SQL travels as one argv string. Never run user input as shell code.
    if "$reader" --sql "$sql" "${binding[@]}" "$@" </dev/null; then
      continue
    else
      code=$?
      if (( code != 2 )); then
        echo "Reader failed with status $code." >&2
        exit "$code"
      fi
    fi
  fi
  prompt_error >&2
  if (( !tty )); then status=2; fi
done
exit "$status"
