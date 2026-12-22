#!/usr/bin/env bash
# group OUTREMOVE, far files: one changed copy at a time (two for the height split), mapped, deleted; numbers in docs/debate/agents/raven/remove_far.txt
cd /home/hex/Clew; S=/home/hex/ai-bridge/slot.sh; R=sim/lab/raven_remove.py; V=/tmp/claude-1000/s/314614984985/scratchpad/raven
for p in "f G502" "t G503"; do read k h <<<"$p"; src=results/neon/raw_hollow_${h}_front_far20_pole.npz
  for m in mean6 median6 rank1 rank3; do $S python3 $R level $src $m >/dev/null; $S python3 $R map ${k}_$m $V/raw_hollow_${h}_front_far20_pole_rv$m.npz; rm -f $V/raw_hollow_${h}_front_far20_pole_rv$m.npz; done
  $S python3 $R split $src; for x in h23 h28; do mv $V/${h}_front_$x.npz $V/raw_hollow_${h}_front_far20_$x.npz; $S python3 $R map ${k}_$x $V/raw_hollow_${h}_front_far20_$x.npz; rm -f $V/raw_hollow_${h}_front_far20_$x.npz; done
done
for k in f t; do echo "== $k"; $S python3 $R score ${k}_before ${k}_own ${k}_mean6 ${k}_median6 ${k}_rank1 ${k}_rank3 ${k}_h23+${k}_h28; done
