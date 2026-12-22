#!/bin/bash
# One villa, one side, one error level: strict and soft map of the SAME scan with the SAME position error (tools/err_sides.sh would give them different errors, because its seed holds the tag). Simulated.
# Usage: tools/slot.sh results/oneside/around/real4/err4.sh <level tag> <pos sigma m> <drift m per m> <extra noise dB> <villa> <side>
cd "$(dirname "$0")/../../../.."; T=$1; v=$5; m=$6; export POS_OWN=1 POS_SIG=$2 POS_DRIFT=$3 NOISE_DB=$4 PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 WALK_Y=-1.8 VILLA=$v CF_LABEL=0.3
r=$PWD/data/err/raw/walk_A_bnd_h_${m}_v$v.npz; e=A_bnd_h_R4$T${m}_v$v; k=data/oneside/walk_$e.npz; S=data/err/r4_${T}_strict; F=data/err/r4_${T}_soft; mkdir -p $S $F; n=spray_${v}_h_${m}_cf0.3_rep.bin
[ -s $S/$n ] && [ -s $F/$n ] && exit; [ -s $r ] || { echo "$v $m no raw scan"; exit 1; }; P="$PWD/.venv/bin/python -W ignore"
ln -sf $r $k; $P sim/lab/split_rows.py $k >/dev/null; C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
CASES=$C OUTTAG=_h_R4$T$m $P sim/lab/audit4_map2.py >/dev/null 2>&1 && mv app/data/spray_${v}_h_R4$T${m}_cf0.3_rep.bin $S/$n && mv app/data/spray_${v}_h_R4$T${m}_cf0.3.bin $F/$n || echo "$T $v $m FAILED"
rm -f data/oneside/walk_${e}_p*.npz $k results/oneside/spray_${v}_h_R4$T${m}_cf0.3*.json; echo "$(date +%T) $T $v $m done"
