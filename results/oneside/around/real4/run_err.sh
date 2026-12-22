#!/bin/bash
# All error levels, villa by villa, three jobs waiting at the shared core slots. Stops itself at 07:00.
cd "$(dirname "$0")/../../../.."; L=results/oneside/around/real4
one() { [ $(date +%H%M) -ge 0700 ] && exit 255; tools/slot.sh results/oneside/around/real4/err4.sh "$@"; }; export -f one
for v in G113 G112 G114 G116 G118 G117 G115 G111 G119 G120; do for l in "c1 0.01 0 0" "c2 0.02 0 0" "c3 0.03 0 0" "d1 0.01 0.005 0" "n6 0 0 6"; do for m in west east back; do echo "$l $v $m"; done; done; done | xargs -P${JOBS:-2} -L1 bash -c 'one "$@"' _ >> $L/err_run.log 2>&1
echo "$(date +%T) all done" >> $L/err_run.log
