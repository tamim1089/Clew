#!/bin/bash
# scores each new 20 m pole file once, in the frozen way (Crane), and prints the score lines
cd /home/hex/Clew; D=docs/debate/agents/crane/auto; mkdir -p $D
for f in results/neon/raw_hollow_G502_{west,front}_far20_pole.npz; do touch $D/$(basename $f .npz).txt; done
while true; do
  for f in results/neon/raw_hollow_*_far20_pole.npz results/neon/raw_hollow_*_far20_pole_fine.npz results/neon/raw_hollow_*_far20_pole_r32.npz results/neon/raw_hollow_*_far20*_aim.npz; do
    [ -s "$f" ] || continue; b=$(basename $f .npz); [ $D/$b.txt -nt $f ] && continue
    [ $(( $(date +%s) - $(stat -c %Y $f) )) -gt 20 ] || continue
    case $b in *_R0*) continue;; esac
    case $b in *_aim) R="sim/lab/crane_far_v3.py $f";; *) R="sim/lab/crane_far_run.py $f";; esac
    /home/hex/ai-bridge/slot.sh .venv/bin/python -W ignore $R > $D/$b.txt 2>&1 || echo "FAILED $b"
    case $b in *_aim) /home/hex/ai-bridge/slot.sh .venv/bin/python -W ignore sim/lab/raven_rank3.py $f > $D/$b.rank3.txt 2>&1 || echo "FAILED rank3 $b";; esac
    case $b in *_aim) /home/hex/ai-bridge/slot.sh .venv/bin/python -W ignore sim/lab/crane_far_v4.py $f > $D/$b.v4.txt 2>&1 || echo "FAILED v4 $b";; esac
    echo "$b"; grep -E "shown" $D/$b.txt | cut -c1-230 | tail -8
  done; sleep 20
done
