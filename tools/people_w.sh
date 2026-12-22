#!/bin/bash
# People told apart by their own movement, flat and weighted detector on the same draws (people_wsep.py). Usage: tools/people_w.sh <villa> <people> <cats> <draws> [seconds per place]
# -> results/oneside/around/people/<villa>.w<people><cats>
cd "$(dirname "$0")/.."; export VILLA=$1 NP=$2 NC=$3 T=${5:-60} WG=${WG:-0,10} HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; O=results/oneside/around/people/$1.w$2$3
[ -s data/oneside/around_people_$1.npz ] || { echo "$1 no people trace"; exit 1; }
seq 0 2 | xargs -P3 -I{} nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/people_wsep.py {} $4 > $O.tmp 2> $O.err && mv $O.tmp $O; echo "$(date +%T) $1 $(wc -l < $O) lines"
