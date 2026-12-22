#!/bin/bash
# Waits for the four sides of G501 from the new scans, then runs both frozen tests once. Laptop, one core.
cd /home/hex/Clew; S=data/err/soft0; f() { [ -s $S/spray_G501_h_$1_cf0.3_rep.bin ]; }
for i in $(seq 235); do f west && f east && f back && { f front || f boom; } && break; sleep 15; done
f west && f east && f back && { f front || f boom; } || { echo "not complete after an hour"; ls $S | grep G501; exit 1; }
sleep 5; F=boom; f front && F=front; date; ls -la --time-style=+%H:%M $S | grep -E "G501_h_(west|east|back|front|boom)_" | awk '{print $6,$7}'
export HARD=1 VILLA=G501 OMP_NUM_THREADS=1 PYTHONPATH=results/oneside/around/v7:sim:sim/lab; P="timeout 110 taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore results/oneside/around/v7"
$P/lines4_stand.py new=$S:west+east+back+$F few_rays=data/few_rays/err/soft0:west+east+back+boom | tee results/oneside/around/v7/stand_G501.txt; $P/lines4_two.py $S results/oneside/around/v7/two_G501.json | tee results/oneside/around/v7/two_G501.txt
