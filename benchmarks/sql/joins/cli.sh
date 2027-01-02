# Sourced from cli_guest.sh after the executable and public launchers
# have been staged. All statements pass through both interfaces.
source /scripts/sql/joins/inputs.sh
(cd "$tmp/data"; sha256sum -c fixtures.sha256 --quiet)
echo "fixtures $(sha256sum < "$tmp/data/fixtures.sha256")"
seen=0
declare -A digests
for manifest in /scripts/sql/joins/answers.txt /scripts/sql/joins/holdout-answers.txt; do
  while read -r name expected; do digests[$name]=$expected; done < "$manifest"
done
for manifest in /scripts/sql/joins/cases.tsv "$tmp/holdout.tsv"; do
  while IFS=$'\t' read -r name kind build query; do
    join_input_files "$tmp/data" "$kind" "$build"
    "$tmp/zeroduck" -q "$query" --dimension "$dimension" -- "${files[@]}" </dev/null >"$tmp/one"
    printf '%s\n.quit\n' "$query" | "$tmp/zeroduck" --dimension "$dimension" -- "${files[@]}" >"$tmp/prompt"
    cmp "$tmp/one" "$tmp/prompt"
    if [[ $ZERODUCK_SQL_READER == default ]]; then
      "$image" -q "$query" --dimension "$dimension" -- "${files[@]}" </dev/null >"$tmp/direct"
      cmp "$tmp/one" "$tmp/direct"
    fi
    observed=$(sha256sum < "$tmp/one")
    [[ ${observed%% *} == "${digests[$name]}" ]] || { echo "Wrong join answer for $name" >&2; exit 1; }
    digest=$(printf %s "$query" | sha256sum)
    printf '%s %s %s %s\n' "$name" "${#files[@]}" "${observed%% *}" "${digest%% *}"
    ((seen+=1))
  done < "$manifest"
done
[[ $seen == 30 ]]
echo 'verified 30 one-shot joins and 30 REPL joins'
