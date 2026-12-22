#!/bin/bash
# What breaks the plan: map the same scans again with the imager believing wrong antenna positions, or with more noise, and score with the frozen rules. Simulated.
# Usage: tools/err_sides.sh <tag> <pos error, m rms> <drift, m per m walked> <extra noise, dB> G101 G102 ...     maps -> data/err/<tag>/, scores -> results/oneside/around/err/<tag>.txt
cd "$(dirname "$0")/.."; T=$1; export POS_OWN=1 POS_SIG=$2 POS_DRIFT=$3 NOISE_DB=$4; shift 4; D=data/err/$T; mkdir -p $D data/err/raw results/oneside/around/err
export T D PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 OMP_NUM_THREADS=1
one() { v=$1; m=$2; o=$D/spray_${v}_h_${m}_cf0.3_rep.bin; [ -s $o ] && return; c=A_bnd_h_${m}_v$v; f=data/oneside/walk_$c.npz; r=data/err/raw/walk_$c.npz
  [ -s $f ] && r=$PWD/$f; [ -s $r ] || timeout 180 colab download -s clew /content/clew/$f $r >/dev/null 2>&1 || { rm -f $r; echo "$v $m no scan"; return; }
  tag=E$T; k=data/oneside/walk_A_bnd_h_$tag${m}_v$v.npz; ln -sf $(realpath $r) $k                     # its own name, so the fetcher's files are not touched
  cap() { nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore "$@"; }; e=A_bnd_h_$tag${m}_v$v; cap sim/lab/split_rows.py $k >/dev/null 2>&1
  C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,); [ $m = boom ] && C=${e}_p2.0,${e}_p2.5; [ $m = pole ] && C=${e}_p2.6; [ $m = boom ] && [ ! -s data/oneside/walk_${e}_p2.5.npz ] && C=${e}_p2.0,${e}_p2.6
  Y=-1.8; [ $m = pole ] && Y=-3.0; WALK_Y=$Y VILLA=$v CF=${CFX:-0.3} REPEAT=${RPX:-1} VCONS=${VCX:-1} STRIP=${STX:-1} CASES=$C OUTTAG=_h_$tag$m cap sim/lab/surface_spray.py > $D/$v$m.log 2>&1; [ -s app/data/spray_${v}_h_$tag${m}_cf0.3.bin ] && mv app/data/spray_${v}_h_$tag${m}_cf0.3.bin app/data/spray_${v}_h_$tag${m}_cf0.3_rep.bin; mv app/data/spray_${v}_h_$tag${m}_cf0.3_rep.bin $o || echo "$v $m FAILED $(tail -1 $D/$v$m.log | cut -c1-120)"
  rm -f data/oneside/walk_${e}_p*.npz $k; }
export -f one
for v in "$@"; do for m in ${MAPS:-pole boom west east back westfoot eastfoot backfoot frontfoot}; do echo $v $m; done; done | xargs -P${JOBS:-2} -L1 bash -c 'one $0 $1'
for v in "$@"; do echo $v; done | VILLAS=1 xargs -P3 -I{} env VILLA={} POS_SIG=0 PYTHONPATH=sim:sim/lab nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/house_plan.py $D $D 0 > results/oneside/around/err/$T.txt; echo "$T: $(python3 sim/lab/agg_plan.py results/oneside/around/err/$T.txt | tail -1)"
