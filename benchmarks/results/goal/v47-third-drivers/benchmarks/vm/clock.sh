#!/bin/bash
# One persistent process provides monotonic timestamps to both timers.
# Keep its pipes out of the CLI coprocess.
clock_start() {
  cp /binset/monotonic "$tmp/monotonic"
  echo "CLOCK_MONOTONIC $(sha256sum "$tmp/monotonic" | cut -d' ' -f1)" >&2
  mkfifo "$tmp/clock.request"
  exec {clock_read}< <(exec "$tmp/monotonic" <"$tmp/clock.request")
  clock_pid=$!
  exec {clock_write}>"$tmp/clock.request"
  clock_now
}

clock_now() {
  printf . >&"$clock_write"
  IFS= read -r -u "$clock_read" -t 10 stamp
  [[ $stamp =~ ^[0-9]+$ ]]
}

clock_stop() {
  exec {clock_write}>&-
  wait "$clock_pid"
  exec {clock_read}<&-
}
