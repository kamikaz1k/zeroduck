# Resolve only test fixture names. Neither the plan nor the SQL depends on this function.
join_input_files() {
  local dir=$1 kind=$2 build=$3 n
  case $kind in
    hits) files=(hits/*.parquet); n=100 ;;
    taxi) files=(taxi/*.parquet); n=12 ;;
    lineitem) files=(/tmp/holdout/balanced/*.parquet); n=12 ;;
    sf1|sf10) files=("$dir/$kind-"*.parquet); n=10 ;;
    random*|miss*|ordered*) files=("$dir/$kind-"*.parquet); n=8 ;;
    *) exit 2 ;;
  esac
  [[ ${#files[@]} == "$n" ]] || { echo "$kind got ${#files[@]} files" >&2; exit 1; }
  dimension=$dir/$build.parquet
}
