#!/bin/bash
# People from ten standing places added together, one villa on 3 cores, about a minute. Usage: tools/people_fuse.sh <villa> [seconds per place, default 20]
# -> results/oneside/around/people/<villa>.fuse<seconds> (one body at a time) and .house<seconds> (3 people, a cat and a shoe at once)
cd "$(dirname "$0")/.."; export VILLA=$1 T=${2:-20} HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; D=$(mktemp -d); O=results/oneside/around/people; P="nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/people_fuse.py"
seq 0 9 | xargs -P3 -I{} $P images {} $D && seq 0 2 | xargs -P3 -I{} $P heights {} $D && $P final $D > $O/$1.fuse$T; seq 0 2 | xargs -P3 -I{} $P house {} $D > $O/$1.house$T; cut -c1-330 $O/$1.fuse$T; rm -rf "$D"
