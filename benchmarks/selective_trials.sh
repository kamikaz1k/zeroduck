#!/bin/bash
export BASELINE=eager
exec bash /scripts/join_trials.sh "$@"
