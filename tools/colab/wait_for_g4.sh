#!/bin/bash
# Asks Colab for a GPU until one is given, for 5 hours at most: G4, then L4, then T4, every 2 minutes. When one is given: starts the far scans on it and ends. Asking costs nothing, a running machine costs units.
cd "$(dirname "$0")/../.."
for i in $(seq 150); do
  for g in G4 L4 T4; do
    a=$(COLAB_CLI_ASSIGN_RETRIES=0 COLAB_CLI_REQUEST_TIMEOUT=60 timeout 80 colab new -s clew --gpu $g 2>&1 | grep -oE "HTTP [0-9]+|imed out" | head -1); sleep 3
    if timeout 30 colab sessions 2>&1 | grep -q '\[clew\]'; then echo "$(date +%T) $g given"; exec bash tools/colab/far_restart.sh go $g; fi
    echo "$(date +%T) no $g (${a:-no answer})"
  done; sleep 120
done; echo "no GPU in 5 hours"
