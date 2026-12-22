#!/bin/bash
# After people_trace_a: coverage and detector on the new villas. G503 is the left-out villa of this round. Needs /content/p4/paths_<villa>_<floor>.npz; villas without it are skipped.
cd /content/clew; export NOPEOPLE=1 T=60 HARD=1 PYTHONPATH=sim:sim/lab; R=/content/out/results/oneside/around/people/v4; mkdir -p $R/b
for v in G501 G502 G503 G504; do for f in 0 1; do [ -s /content/p4/paths_${v}_$f.npz ] || continue; export VILLA=$v FLOOR=$f
 [ -s $R/cover_${v}_$f.npz ] || nice -n 10 python3 -W ignore sim/lab/people_v4_cover.py
 for p in 10 16 24 32; do [ -s $R/b/${v}_${f}_$p.jsonl ] || PLACES=$p DRAWS=20 OUT3=$R/b/${v}_${f}_$p.jsonl nice -n 10 python3 -W ignore sim/lab/people_v4_run.py; done
done; done
nice -n 10 python3 -W ignore sim/lab/people_v4_places.py $R/cover_G50*.npz; nice -n 10 python3 -W ignore sim/lab/people_v4_score.py $R/b/*.jsonl
