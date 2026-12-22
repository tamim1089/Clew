#!/bin/bash
# People paths, 32 places, both floors, plus the still house. One floor at a time; floors that are there are skipped, so it can be sent again after a stop.
cd /content/clew; mkdir -p /content/p4; export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=2
for v in G505 G506 G507; do
 for f in 0 1; do [ -s /content/p4/paths_${v}_$f.npz ] || VILLA=$v FLOOR=$f python3 -W ignore sim/lab/people_v4_paths.py 2>&1 | tail -n 3; done
 [ -s /content/p4/still_$v.npz ] || ALL28=1 VILLA=$v python3 -W ignore sim/lab/people_v3_paths.py 2>&1 | tail -n 1
done
