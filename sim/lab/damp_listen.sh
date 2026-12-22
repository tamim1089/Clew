#!/bin/bash
# Maps of the same scans with longer listening: the noise falls by DB, which is 10^(DB/10) times the time per metre. Simulated. On Colab.
# Usage: listen.sh <DB> <villa> <map> ...     strict maps -> /content/out/data/err/listen<DB>s, soft -> /content/out/data/err/listen<DB>
cd /content/clew; DB=$1; v=$2; shift 2; mkdir -p /content/out/data/err/listen$DB /content/out/data/err/listen${DB}s; export VILLA=$v NOISE_DB=-$DB HARD=1 POS_SIG=0 CF_LABEL=0.3
for m in "$@"; do f=data/oneside/walk_A_bnd_h_${m}_v$v.npz; [ -s $f ] || { echo "$v $m no scan"; continue; }; [ -s /content/out/data/err/listen$DB/spray_${v}_h_${m}_cf0.3_rep.bin ] && continue
  c=A_bnd_h_L${DB}${m}_v$v; ln -sf $PWD/$f data/oneside/walk_$c.npz; python3 -W ignore sim/lab/split_rows.py data/oneside/walk_$c.npz; C=$(ls data/oneside/walk_${c}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
  y=-1.8; [ $m = pole ] && { y=-3.0; C=${c}_p2.6; }
  CASES=$C OUTTAG=_h_L$DB$m WALK_Y=$y python3 -W ignore sim/lab/audit4_map2.py > /tmp/listen_$DB$v$m.log 2>&1 && mv app/data/spray_${v}_h_L$DB${m}_cf0.3_rep.bin /content/out/data/err/listen${DB}s/spray_${v}_h_${m}_cf0.3_rep.bin && mv app/data/spray_${v}_h_L$DB${m}_cf0.3.bin /content/out/data/err/listen$DB/spray_${v}_h_${m}_cf0.3_rep.bin && echo "$v $m $DB dB ok" || echo "$v $m FAILED $(tail -1 /tmp/listen_$DB$v$m.log | cut -c1-200)"
  rm -f data/oneside/walk_${c}.npz data/oneside/walk_${c}_p*.npz; done
