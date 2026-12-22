#!/bin/bash
cd /home/hex/Clew; export OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab; O=results/oneside/around/v8/curve
for c in 1 0; do echo "=== clean $c"; taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/lines4_echo_habit.py data/err/v8_score/clean$c data/err/v8_curve/habit_clean$c.json 2>&1 | tee $O/habit_clean$c.txt; done; date
