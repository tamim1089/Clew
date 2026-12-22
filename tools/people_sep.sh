#!/bin/bash
# People told apart by their own movement (people_sep.py), one villa on 3 cores. Usage: tools/people_sep.sh <villa> [seconds per place, default 60]
# -> results/oneside/around/people/<villa>.sep<seconds> (3 people, a cat and a shoe at once, 6 draws) and .one<seconds> (one person alone, 12 draws)
cd "$(dirname "$0")/.."; export VILLA=$1 T=${2:-60} HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; O=results/oneside/around/people; P="nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/people_sep.py"
[ -s data/oneside/around_people_$1.npz ] || { echo "$1 no people trace"; exit 1; }
seq 0 2 | xargs -P3 -I{} $P {} 6 > $O/$1.sep$T.tmp && mv $O/$1.sep$T.tmp $O/$1.sep$T; seq 0 2 | NP=1 NC=0 xargs -P3 -I{} $P {} 12 > $O/$1.one$T.tmp && mv $O/$1.one$T.tmp $O/$1.one$T; echo "$(date +%T) $1 $(wc -l < $O/$1.sep$T) + $(wc -l < $O/$1.one$T) draws"
