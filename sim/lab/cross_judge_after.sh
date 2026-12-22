#!/bin/bash
# Only the judging of cross_judge_run.sh, same fixed order; waits until the score of the old rule is finished on the laptop (lead, 13:58).
cd /home/hex/Clew; L=results/cpu_logs; O=results/oneside/around/v10; R=$O/judge.txt
S=results/oneside/around/v8/score_G502_G505.txt; for i in $(seq 1400); do grep -qs "^exit\|score finished" $S.done && break; sleep 15; done; grep -qs "score finished" $S.done || { echo "score not finished, judge not run"; exit 1; }
n() { ls $1 2>/dev/null | grep -cE "^$2_[0-9]+\.npz$"; }; full() { [ "$(n $O/cross_G501 shut)" = 18 ] && [ -s $O/cross_G501/airshared.npz ] && [ "$(n $O/cross shut)" = 18 ] && [ "$(n $O/cross none)" = 18 ]; }
for i in $(seq 600); do full && break; sleep 15; done; sleep 15; full || { echo "runs not complete: G501 shut $(n $O/cross_G501 shut), G502 shut $(n $O/cross shut), none $(n $O/cross none)"; exit 1; }
export HARD=1 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; J="taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore sim/lab/cross_judge_field.py"; date > $R
for o in out const; do export OUTSIDE=$o; a=$(VILLA=G501 $J $O/cross_G501 shut | tail -1); echo "$a" >> $R; T=$(echo "$a" | sed 's/.*| T \([0-9.]*\) dB.*/\1/'); for k in shut none; do VILLA=G502 $J $O/cross $k $T | tail -1 >> $R; done; done; cat $R
