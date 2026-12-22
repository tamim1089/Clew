#!/bin/bash
# Waits for the plain scans of the villas, checks the scans (scan_check.py) and that the frozen code is unchanged, runs once. Usage: lines4_echo_wait.sh places|score <log> <villa> ...
what=$1 log=$2; shift 2; P=results/oneside/around/profile
full() { for v in "$@"; do for m in west east back boom; do [ -s $P/${v}_$m.npz ] || return 1; done; done; }
for i in $(seq 1000); do full "$@" && break; sleep 15; done; sleep 20
full "$@" || { echo "time ran out, not all home"; ls $P; exit 1; }
sha256sum sim/lab/lines4_echo.py sim/lab/lines4_plan.py sim/lab/up_subtract.py | cut -c1-16 | cmp - results/oneside/around/v8/frozen.txt || { echo "code changed since it was frozen, not run"; exit 1; }
K=(); for v in "$@"; do for m in west east back boom; do K+=(${v}_$m); done; done
.venv/bin/python sim/lab/lines4_echo_marks.py $P ${K[@]} || { echo "wrong scan settings, rule NOT run"; exit 1; }
chk=${log%.txt}_check.txt; OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/scan_check.py ${K[@]} > $chk 2>&1; r=$?; cut -c1-260 $chk
if [ $r != 0 ] || grep -q "FAULTY" $chk; then echo "scan check not passed (exit $r), rule NOT run"; exit 1; fi
date | tee $log; sim/lab/lines4_echo.sh $what $P data/err/v8_$what "$@" >> $log 2>&1; echo "exit $?"; [ $what = places ] && for c in 0 1; do OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/lines4_echo_deep.py places data/err/v8_$what/clean$c "$@" >> $log; done; date
