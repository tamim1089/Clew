#!/bin/bash
# The one score run of the old rule on G502 to G505. Only on the lead's word. Runs once: refuses if a result is there.
cd /home/hex/Clew; S=results/oneside/around/v8/score_G502_G505.txt; [ -e $S ] && { echo "score exists already, not run again"; exit 1; }
for k in G502 G503 G504 G505; do for m in west east back boom; do [ -s results/oneside/around/profile/${k}_$m.npz ] || { echo "missing ${k}_$m"; exit 1; }; done; done
free -m | sed -n 2p; bash sim/lab/lines4_echo_wait.sh score $S G502 G503 G504 G505; [ -e data/err/v8_score/score_clean1_band0.json ] && echo "score finished $(date)" | tee $S.done
