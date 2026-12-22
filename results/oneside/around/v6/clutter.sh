#!/bin/bash
# On Colab only. One villa with effects put into every raw scan, new strict and soft maps, then the cache file for lines4_learn.py. Simulated.
# Usage: clutter.sh <villa> <name> <effects> <clutter level>     -> /content/walls/<name>/{strict,soft,street,cache}. Changed scans stay in data/oneside as walk_A_bnd_h_RE<name>...
cd /content/clew; export VILLA=$1 HARD=1 CLUTTER=$4 PYTHONPATH=sim:sim/lab; v=$1 T=$2; R=/content/walls/$T; mkdir -p $R/strict $R/soft $R/street $R/cache
[ -s $R/cache/$v.npz ] && exit
for m in west east back westfoot eastfoot backfoot boom pole; do
  r=data/oneside/walk_A_bnd_h_${m}_v$v.npz; [ -s $r ] || { echo "$v $m no raw scan"; continue; }; e=A_bnd_h_RE$T${m}_v$v; [ $m = pole ] && y=-3.0 || y=-1.8
  python3 -W ignore results/oneside/around/v6/stress6.py $r data/oneside/walk_$e.npz $3 > $R/$v.$m.log 2>&1 && python3 -W ignore sim/lab/split_rows.py data/oneside/walk_$e.npz >> $R/$v.$m.log 2>&1
  C=$(ls data/oneside/walk_${e}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,); [ $m = pole ] && C=$(echo $C | tr , '\n' | grep '_p2.6$')
  if CASES=$C OUTTAG=_h_RE$T$m WALK_Y=$y python3 -W ignore sim/lab/audit4_map2.py >> $R/$v.$m.log 2>&1; then
    n=spray_${v}_h_${m}_cf0.3_rep.bin; case $m in boom|pole) d=street;; *) d=strict;; esac; mv app/data/spray_${v}_h_RE$T${m}_cf0.3_rep.bin $R/$d/$n; mv app/data/spray_${v}_h_RE$T${m}_cf0.3.bin $R/soft/$n; echo "$(date +%T) $v $m ok"
  else echo "$v $m FAILED: $(tail -2 $R/$v.$m.log)"; fi
done
for m in boom pole; do n=spray_${v}_h_${m}_cf0.3_rep.bin; [ -s $R/street/$n ] || { cp /content/walls/clean/street/$n $R/street/; [ $m = boom ] && cp /content/walls/clean/soft/$n $R/soft/; }; done; n=spray_${v}_h_frontfoot_cf0.3_rep.bin; [ -s /content/walls/clean/strict/$n ] && cp /content/walls/clean/strict/$n $R/strict/
python3 -W ignore sim/lab/lines4_cache.py $R/street $R/strict $R/soft $R/cache && echo "$(date +%T) $v $T cache ok"
