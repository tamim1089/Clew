#!/bin/bash
# Maps of the scans traced with front and back faces (walk_slab.py). Usage: maps.sh <seconds> G41 G42     -> data/err/slabfull_{strict,soft}, raw scans kept in data/err/raw until the door test is done
cd "$(dirname "$0")/../../../.."; END=$(( $(date +%s) + $1 )); shift; export HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 WALK_Y=-1.8 CF_LABEL=0.3 POS_OWN=1 POS_SIG=0 POS_DRIFT=0 NOISE_DB=0 PYTHONPATH=$PWD/sim:$PWD/sim/lab S=data/err/slabfull_strict F=data/err/slabfull_soft; mkdir -p $S $F
one() { export VILLA=$1; m=$2; k=$3; r=data/err/raw/walk_A_bnd_h_${m}${k}slab_v$1.npz; e=A_bnd_h_SF${m}${k}_v$1; n=spray_$1_h_${m}${k}_cf0.3_rep.bin; P="$PWD/.venv/bin/python -W ignore"
  ln -sf $PWD/$r data/oneside/walk_$e.npz; $P sim/lab/split_rows.py data/oneside/walk_$e.npz >/dev/null; C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
  CASES=$C OUTTAG=_h_SF$m$k $P sim/lab/audit4_map2.py >/dev/null 2>&1 && mv app/data/spray_$1_h_SF$m${k}_cf0.3_rep.bin $S/$n && mv app/data/spray_$1_h_SF$m${k}_cf0.3.bin $F/$n || echo "$1 $m$k FAILED"
  rm -f data/oneside/walk_$e.npz data/oneside/walk_${e}_p*.npz results/oneside/spray_$1_h_SF$m${k}_cf0.3*.json; echo "$(date +%T) $1 $m$k mapped"; }
export -f one
while [ $(date +%s) -lt $END ]; do left=0
  for v in "$@"; do for k in low foot ""; do for m in west east back; do r=data/err/raw/walk_A_bnd_h_${m}${k}slab_v$v.npz; [ -s $S/spray_${v}_h_${m}${k}_cf0.3_rep.bin ] && continue; left=1
    [ -s $r ] || { timeout 100 colab download -s clew /content/clew/data/oneside/$(basename $r) $r.part >/dev/null 2>&1 && mv $r.part $r || rm -f $r.part; }; [ -s $r ] && { while [ $(jobs -r | wc -l) -ge 2 ]; do sleep 1; done; tools/slot.sh bash -c "one $v $m '$k'" & }; done; done; wait; done
  [ $left = 0 ] && break; sleep 20; done
