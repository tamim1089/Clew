#!/bin/bash
# Raw echo rule: features as scanned and cleaned, then places or score, four ways at once. Usage: lines4_echo.sh places|score <profile> <out> <villa> ...
what=$1 prof=$2 out=$3; shift 3; export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; P="taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/lines4_echo.py"
for c in 0 1; do CLEAN=$c $P features $prof $out/clean$c "$@" || exit 1; done
for b in 0 1; do for c in 0 1; do echo; echo "=== clean $c, band $b"; if [ $what = score ]; then WITH_BAND=$b $P score $out/clean$c $out/score_clean${c}_band$b.json "$@"; else WITH_BAND=$b $P places $out/clean$c "$@"; fi || exit 1; done; done
