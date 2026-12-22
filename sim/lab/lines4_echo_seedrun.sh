#!/bin/bash
# Sends the second look when G503 back is home, waits for it and for the rest of G503 and G502, then compares once.
P=results/oneside/around/profile; T=results/oneside/around/profile_seed43; have() { for f in "$@"; do [ -s $P/$f.npz ] || return 1; done; }
for i in $(seq 1000); do have G503_back && break; sleep 15; done; have G503_back || { echo "G503 not home, nothing sent"; exit 1; }
sleep 5; .venv/bin/python sim/lab/lines4_echo_marks.py $P G503_back || { echo "wrong scan settings, nothing sent"; exit 1; }
date; tools/colab/job.sh tools/colab/walls_seed43.sh || { echo "sending failed"; exit 1; }
for i in $(seq 500); do [ -s $T/G503_back.npz ] && have G503_west G503_east G503_boom G502_west G502_east G502_back G502_boom && break; sleep 15; done; sleep 20; date; cat results/cpu_logs/walls_seed43.log
[ -s $T/G503_back.npz ] && have G502_west G502_east G502_back G502_boom || { echo "second look or G502 not home"; exit 1; }
NOHOLLOW=1 .venv/bin/python sim/lab/lines4_echo_marks.py $T G503_back && .venv/bin/python sim/lab/lines4_echo_marks.py $P G503_west G503_east G503_boom G502_west G502_east G502_back G502_boom || { echo "wrong scan settings, not compared"; exit 1; }
CLEAN=1 OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/lines4_echo_seed.py $P $T G503 back G502 2>&1 | tee results/oneside/around/v8/seed_G503_back.txt
