#!/bin/bash
# Transport only. The ZeroLang reader parses the actual SQL and owns CSV.
prompt_help() {
  printf '%s\n' \
    'SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;' \
    'Use this spacing and case. Change column names, comparison and integer.' \
    'Comparisons   =  <>  <  <=  >  >=' \
    'Output        matching rows, sum of defined values (or NULL)' \
    'Commands      .help  .quit  .exit   /   one statement per line'
}

prompt_error() {
  echo 'Query rejected. Check the SQL template, column names, integer bounds and input files. Try .help.'
}

statement() {
  # Strip only line framing. Keep interior text intact. Block the compact
  # CLI predicate delimiters, embedded statements and multiline arguments.
  sql=$1
  sql=${sql#"${sql%%[![:space:]]*}"}
  sql=${sql%"${sql##*[![:space:]]}"}
  sql=${sql%;}
  sql=${sql%"${sql##*[![:space:]]}"}
  [[ -n $sql && $sql != *[';|&:']* && $sql != *$'\n'* && $sql != *$'\r'* ]]
}

# The launcher sources the helpers for --sql. The loop itself runs beside
# the reader, so the Docker container starts only once in an interactive run.
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then return 0; fi
set -eu
export LC_ALL=C
reader=$1
shift
tty=0
status=0
options=(-r)
if [[ -t 0 && -t 1 ]]; then
  tty=1
  unset HISTFILE
  options+=(-e -p 'zeroduck> ')
  printf 'ZeroDuck   /   t spans %d Parquet file(s)   /   trusted inputs only\n' "$#"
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
    if "$reader" --sql "$sql" '' '' "$@" </dev/null; then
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
