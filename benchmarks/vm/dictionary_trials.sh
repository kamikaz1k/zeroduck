#!/bin/bash
# Keep the timing loop identical to the historical, checksummed driver.
# Change only its call to the case setup function in the input stream.
set -euo pipefail
source /scripts/vm/dictionary_cases.sh
(cd /tmp/holdout/dictionaries && sha256sum -c --quiet /inputs/dictionaries.sha256)
[[ $(grep -Fc '  scan_setup "$item"' /scripts/vm/scan_trials.sh) == 1 ]]
source <(sed 's/^  scan_setup "$item"$/  dictionary_setup "$item"/' /scripts/vm/scan_trials.sh)
