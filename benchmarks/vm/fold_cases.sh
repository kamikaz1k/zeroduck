# Dedicated fixture. The trial wrapper still uses the common timer and engine orders.
fold_root=/tmp/holdout/fold
mkdir -p "$fold_root"
cp /inputs/fold/* "$fold_root/"
(cd "$fold_root" && sha256sum -c --quiet /inputs/fold.sha256)
fold_setup() {
  local key=${1#structured-}
  [[ $key =~ ^(lead16|center16|tail16|center48|binary96|pathtext)$ ]]
  files=("$fold_root"/keys-*.parquet)
  [[ ${#files[@]} == 8 ]]
  rank_field=0
  rank_rows=10
  args=("$key" ne : '%' '+@' "${files[@]}")
  sql="SELECT count(DISTINCT $key) FROM read_parquet('$fold_root/keys-*.parquet') WHERE $key<>''::BLOB;"
}
