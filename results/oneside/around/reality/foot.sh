#!/bin/bash
# The low (foot) scans of a villa with the same effects as its side scans, then the score of everything together. Only the street maps stay clean (their raw scans are gone).
# Usage: foot.sh G42 <label of the side maps> <effects>     -> label <label>F
cd "$(dirname "$0")/../../../.."; export v=$1 T=$2 W=$3 HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 WALK_Y=-1.8 VILLA=$1 CF_LABEL=0.3 POS_OWN=1 POS_SIG=0 POS_DRIFT=0 NOISE_DB=0 PYTHONPATH=$PWD/sim:$PWD/sim/lab O=results/oneside/around/reality
export S=data/err/re_${T}F_strict F=data/err/re_${T}F_soft; mkdir -p $S $F
for m in west east back; do for k in strict soft; do ln -sf $PWD/data/err/re_${T}_$k/spray_${v}_h_${m}_cf0.3_rep.bin data/err/re_${T}F_$k/; done; done
one() { m=$1; e=A_bnd_h_RF$T${m}_v$v; n=spray_${v}_h_${m}_cf0.3_rep.bin; P="$PWD/.venv/bin/python -W ignore"; r=data/err/raw/walk_A_bnd_h_${m}_v$v.npz
  [ -s $S/$n ] && [ -s $F/$n ] && exit; $P $O/stress.py $r data/oneside/walk_$e.npz $W >/dev/null || exit 1; $P sim/lab/split_rows.py data/oneside/walk_$e.npz >/dev/null
  C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
  CASES=$C OUTTAG=_h_RF$T$m $P sim/lab/audit4_map2.py >/dev/null 2>&1 && mv app/data/spray_${v}_h_RF$T${m}_cf0.3_rep.bin $S/$n && mv app/data/spray_${v}_h_RF$T${m}_cf0.3.bin $F/$n || echo "$v $m FAILED"
  rm -f data/oneside/walk_$e.npz data/oneside/walk_${e}_p*.npz results/oneside/spray_${v}_h_RF$T${m}_cf0.3*.json; echo "$(date +%T) $v $T $m mapped"; }
export -f one; printf "westfoot\neastfoot\nbackfoot\nfrontfoot\n" | xargs -P3 -I{} tools/slot.sh bash -c 'one {}'
tools/slot.sh $O/score4.sh ${T}F $S $F $v
