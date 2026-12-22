#!/bin/bash
# Fetch one scan from the Colab machine and make its strict and soft map, no added error. Simulated.
# Usage: map4.sh <remote name, e.g. west_vG113_gap2.5> <side> <villa> <tag>    maps -> data/err/r4_<tag>_{strict,soft}/
cd "$(dirname "$0")/../../../.."; n=$1; m=$2; v=$3; T=$4; export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 WALK_Y=-1.8 VILLA=$v CF_LABEL=0.3 POS_SIG=0
S=data/err/r4_${T}_strict; F=data/err/r4_${T}_soft; mkdir -p $S $F; o=spray_${v}_h_${m}_cf0.3_rep.bin; [ -s $S/$o ] && [ -s $F/$o ] && exit 0; e=A_bnd_h_R4${T//./}${m}_v$v; k=data/oneside/walk_$e.npz; P="$PWD/.venv/bin/python -W ignore"
[ -s $k ] || timeout 180 colab download -s clew /content/clew/data/oneside/walk_A_bnd_h_$n.npz $k >/dev/null 2>&1; [ -s $k ] || { rm -f $k; echo "$n not there yet"; exit 1; }
$P sim/lab/split_rows.py $k >/dev/null; C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
CASES=$C OUTTAG=_h_R4$T$m $P sim/lab/audit4_map2.py > /dev/null 2> results/oneside/around/real4/map4_$e.err && mv app/data/spray_${v}_h_R4$T${m}_cf0.3_rep.bin $S/$o && mv app/data/spray_${v}_h_R4$T${m}_cf0.3.bin $F/$o && rm -f results/oneside/around/real4/map4_$e.err || echo "$n FAILED"
rm -f data/oneside/walk_${e}_p*.npz $k results/oneside/spray_${v}_h_R4$T${m}_cf0.3*.json; echo "$(date +%T) $n mapped"
