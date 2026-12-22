#!/bin/bash
# Reality stress: maps and version 3 score of one villa with effects added to the clean scans. Usage: run.sh G42 all clutter,bands,chan,floor
cd "$(dirname "$0")/../../../.."; export v=$1 T=$2 W=$3 HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 WALK_Y=-1.8 VILLA=$1 CF_LABEL=0.3 POS_OWN=1 POS_SIG=0 POS_DRIFT=0 NOISE_DB=0 PYTHONPATH=$PWD/sim:$PWD/sim/lab O=results/oneside/around/reality
export S=data/err/re_${T}_strict F=data/err/re_${T}_soft; mkdir -p $S $F
one() { m=$1; e=A_bnd_h_RE$T${m}_v$v; n=spray_${v}_h_${m}_cf0.3_rep.bin; P="$PWD/.venv/bin/python -W ignore"; r=data/oneside/walk_A_bnd_h_${m}_v$v.npz
  [ -s $S/$n ] && [ -s $F/$n ] && exit; [ -s $r ] || { echo "$v $m: no raw scan"; exit 1; }; $P $O/stress.py $r data/oneside/walk_$e.npz $W || exit 1; $P sim/lab/split_rows.py data/oneside/walk_$e.npz >/dev/null
  C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
  CASES=$C OUTTAG=_h_RE$T$m $P sim/lab/audit4_map2.py >/dev/null 2>&1 && mv app/data/spray_${v}_h_RE$T${m}_cf0.3_rep.bin $S/$n && mv app/data/spray_${v}_h_RE$T${m}_cf0.3.bin $F/$n || echo "$v $m FAILED"
  rm -f data/oneside/walk_$e.npz data/oneside/walk_${e}_p*.npz results/oneside/spray_${v}_h_RE$T${m}_cf0.3*.json; echo "$(date +%T) $v $T $m mapped"; }
export -f one; printf "west\neast\nback\n" | xargs -P3 -I{} tools/slot.sh bash -c 'one {}'
for m in westfoot eastfoot backfoot frontfoot; do ln -sf $PWD/data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin $S/; done
tools/slot.sh .venv/bin/python -W ignore sim/lab/lines.py data/pc1 $S $F > $O/$v.$T; echo "$(date +%T) $v $T: $(tail -1 $O/$v.$T)"
