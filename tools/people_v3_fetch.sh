#!/bin/bash
# Fetch a finished batch. Usage: tools/people_v3_fetch.sh <batch> [seconds to wait]
cd "$(dirname "$0")/.."; O=results/oneside/around/people/v3/$1; T=$(mktemp); END=$(( $(date +%s) + ${2:-100} )); mkdir -p $O
while [ $(date +%s) -lt $END ]; do tools/people_v3_gpu.sh get /content/p3/$1.out.tgz $T > /dev/null; [ -s $T ] && tar xzf $T -C $O && { echo "$(date +%T) $1 back"; cat $O/all.txt; rm $T; exit 0; }; sleep 5; done; echo "$1 not ready"
