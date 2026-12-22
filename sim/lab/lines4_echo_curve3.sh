#!/bin/bash
# Ceiling, curve, scatter of the frozen rule, cleaned (1) and as scanned (0), one core.
cd /home/hex/Clew; export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=results/oneside/around/v8/curve; mkdir -p $O data/err/v8_curve
sha256sum sim/lab/lines4_echo.py sim/lab/lines4_plan.py sim/lab/up_subtract.py | cut -c1-16 | cmp - results/oneside/around/v8/frozen.txt || exit 1
for job in "strip 1" "strip 0" "small 1" "small 0" "scatter 1" "scatter 0" "curve 0"; do n=${job% *}; c=${job#* }; w=$n; s=sim/lab/lines4_echo_curve.py; case $n in strip|small) s=sim/lab/lines4_echo_strip.py;; esac; [ $n = scatter ] && w="scatter 5";  [ "$(free -m | awk '/Mem/{print $7}')" -gt 2500 ] || { echo "memory low, stopped before $w $c"; exit 1; }; date; taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore $s data/err/v8_score/clean$c data/err/v8_curve/${n}_clean$c.json $w 2>&1 | tee $O/${n}_clean$c.txt; done; date | tee $O/ALLDONE
