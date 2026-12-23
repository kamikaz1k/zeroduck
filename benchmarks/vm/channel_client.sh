# Bash test client. LC_ALL=C is required so that length counts bytes.
# Only one trusted caller writes a request. No CLI argument can contain NUL.
channel_size() {
  local arg
  channel_bytes=$#
  for arg in "$@"; do channel_bytes=$((channel_bytes+${#arg})); done
  ((channel_bytes>0 && channel_bytes<=1048576 && $#<=65534))
}

channel_request() {
  printf '%08d' "$channel_bytes" && printf '%s\0' "$@"
}

channel_frame() {
  channel_size "$@" && channel_request "$@"
}

channel_result() {
  local row
  while IFS= read -r -t 120 -u "$receive" row; do
    if [[ $row == . ]]; then return 0; fi
    printf '%s\n' "$row"
  done
  return 1
}
