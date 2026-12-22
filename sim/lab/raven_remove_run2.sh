#!/usr/bin/env bash
# rank3 and mean6 on G502 west pole and drone, then the made-up-wall check for both
cd /home/hex/Clew; S=/home/hex/ai-bridge/slot.sh; R=sim/lab/raven_remove.py; V=/tmp/claude-1000/s/314614984985/scratchpad/raven
for p in "w pole" "d drone"; do read k kd <<<"$p"; for m in mean6 rank3; do $S python3 $R level results/neon/raw_hollow_G502_west_far20_$kd.npz $m >/dev/null; f=$V/raw_hollow_G502_west_far20_${kd}_rv$m.npz; $S python3 $R map ${k}_$m $f; rm -f $f; done; done
$S python3 $R score w_before w_own w_mean6 w_rank3; $S python3 $R score d_before d_own d_mean6 d_rank3
for m in mean6 rank3; do $S python3 sim/lab/raven_remove_plant.py results/neon/raw_hollow_G502_west_far20_pole.npz $m; done
