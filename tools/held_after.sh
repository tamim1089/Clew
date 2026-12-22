#!/bin/bash
# After tools/held_local.sh: the two-mount rule per villa, then the table. Usage: tools/held_after.sh <file with held_local.sh's output>
cd "$(dirname "$0")/.."; O=results/oneside/held; export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 OMP_NUM_THREADS=1 WALK_Y=-3.0
for n in $(seq 21 40); do v=G$n; P=app/data/spray_${v}_h_pole_cf0.3_rep.bin; B=app/data/spray_${v}_h_boom_cf0.3_rep.bin
 for i in $(seq 1 720); do ls $O/boom_${v}_*.json $O/pole_${v}_*.json >/dev/null 2>&1 && break; [ -e $O/logs/trace_G$((n+1))_pole.log ] && break; grep -q "LOCAL DONE\|stopped by" "$1" && break; sleep 20; done
 [ -s $P ] && [ -s $B ] && VILLA=$v taskset -c 0-2 nice -n 19 .venv/bin/python -W ignore sim/lab/two_mounts.py $P $B 2>>$O/logs/two.log | tail -1 > $O/two_$v.json || echo "no pair for $v"
done; .venv/bin/python tools/held_report.py | tee $O/report.txt; echo "AFTER DONE"
