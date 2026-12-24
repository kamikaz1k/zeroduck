#!/bin/bash
# Fetch a named, pinned GitHub blob. Only a verified local path goes to the reader.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
manifest="$root/examples/github-blobs.txt"
[[ $# == 1 && $1 == github:* ]] || exit 2
name=${1#github:}
found=0
while read -r alias repo blob sha size path; do
  [[ $alias != '#' && -n $alias && $alias == "$name" ]] || continue
  [[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && $blob =~ ^[0-9a-f]{40}$ &&
     $sha =~ ^[0-9a-f]{64}$ && $size =~ ^[0-9]+$ ]] || exit 2
  found=1
  break
done <"$manifest"
if (( !found )); then
  echo "Unknown GitHub input $1. See examples/github-blobs.txt." >&2
  exit 2
fi

dir="$root/.build/github"
mkdir -p "$dir"
file="$dir/$sha.parquet"
verify() {
  [[ -f $1 && ! -L $1 && $(wc -c <"$1") -eq $size ]] || return 1
  local hash
  if command -v sha256sum >/dev/null; then
    hash=$(sha256sum <"$1") || return 1
  else
    hash=$(shasum -a 256 <"$1") || return 1
  fi
  [[ ${hash%% *} == "$sha" ]]
}
if ! verify "$file"; then
  if [[ ${ZERODUCK_OFFLINE:-0} == 1 ]]; then
    echo "No verified cache entry for $1 in offline mode." >&2
    exit 2
  fi
  echo "Fetching $repo/$path from GitHub ($size bytes)" >&2
  tmp=$(mktemp "$dir/download.XXXXXXXX")
  trap 'rm -f "$tmp"' EXIT
  endpoint="repos/$repo/git/blobs/$blob"
  accept='Accept: application/vnd.github.raw+json'
  # A public checkout also works when gh is installed but signed out.
  if command -v gh >/dev/null && gh auth status --hostname github.com >/dev/null 2>&1; then
    gh api --hostname github.com -H "$accept" "$endpoint" >"$tmp"
  else
    curl -fsSL --proto '=https' --proto-redir '=https' -H "$accept" \
      "https://api.github.com/$endpoint" -o "$tmp"
  fi
  verify "$tmp" || { echo "Size or SHA-256 mismatch for $1." >&2; exit 2; }
  # The Docker reader uses an unprivileged UID. Mount only the verified file.
  chmod 644 "$tmp"
  mv -f "$tmp" "$file"
  trap - EXIT
fi
printf '%s\n' "$file"
