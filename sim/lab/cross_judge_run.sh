#!/bin/bash
# Method 6 as judge, 18 sender places (lead, 13:20). Starts the full-field jobs when the edge table and my own four jobs are finished, then judges in the fixed order: T on G501, G502 with that T, control.
cd /home/hex/Clew; L=results/cpu_logs; O=results/oneside/around/v10; R=$O/judge.txt
edge() { if [ -e $L/realism_edge_b.log ]; then grep -qs ALLDONE $L/realism_edge_b.log; else grep -qs ALLDONE $L/realism_edge_a.log && sleep 90 && [ ! -e $L/realism_edge_b.log ]; fi; }      # job b ends job a, which then prints ALLDONE too early
grep -q PASS $O/shared_check.txt || { echo "shared air run not checked, nothing started"; exit 1; }
ready=0; for i in $(seq 480); do edge && [ "$(grep -ls '^END' $L/walls_cross_[0-3].log | wc -l)" = 4 ] && { ready=1; break; }; sleep 15; done
[ $ready = 1 ] || { echo "edge table or my first jobs not finished in 2 hours, nothing started"; exit 1; }
date; tools/colab/job.sh tools/colab/walls_cross/walls_crossc_0.sh sim/lab/cross6.py sim/lab/fdtd2.c; for i in 1 2 3; do tools/colab/job.sh tools/colab/walls_cross/walls_crossc_$i.sh; done
n() { ls $1 2>/dev/null | grep -cE "^$2_[0-9]+\.npz$"; }; full() { [ "$(n $O/cross_G501 shut)" = 18 ] && [ -s $O/cross_G501/airshared.npz ] && [ "$(n $O/cross shut)" = 18 ] && [ "$(n $O/cross none)" = 18 ]; }
for i in $(seq 600); do full && break; sleep 15; done; sleep 15; full || { echo "runs not complete: G501 shut $(n $O/cross_G501 shut), G502 shut $(n $O/cross shut), none $(n $O/cross none)"; exit 1; }
export HARD=1 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; J="taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/cross_judge_field.py"; date > $R
for o in out const; do export OUTSIDE=$o; a=$(VILLA=G501 $J $O/cross_G501 shut | tail -1); echo "$a" >> $R; T=$(echo "$a" | sed 's/.*| T \([0-9.]*\) dB.*/\1/'); for k in shut none; do VILLA=G502 $J $O/cross $k $T | tail -1 >> $R; done; done; cat $R
