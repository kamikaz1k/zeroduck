# Warm CLI control for the executable two-filter subset of the reports.
paths=(hits/[0-9].parquet hits/[0-9][0-9].parquet)
[[ ${#paths[@]} == 100 ]]
printf -v files "'%s'," "${paths[@]}"
threads=8
mode='+@'
for shape in july day-window no-hits partial; do
  pred=(CounterID eq 62)
  counter='CounterID=62'
  case $shape in
    july) lo=15887; hi=15918 ;;
    day-window) lo=15901; hi=15902 ;;
    no-hits) lo=15900; hi=15901 ;;
    partial) lo=15890; hi=15904; counter='CounterID>=17 AND CounterID<1000'; pred=(CounterID ge '17&lt1000') ;;
  esac
  name="$shape-100m-8"
  args=(--and EventDate ge "$lo&lt$hi" "${pred[@]}" '*' "$mode" "${paths[@]}")
  sql="SELECT count(*) FROM read_parquet([${files%,}]) WHERE $counter AND EventDate >= $lo AND EventDate < $hi;"
  timed_pair
  cat /tmp/ref >&2
done
