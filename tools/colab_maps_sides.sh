#!/bin/bash
# Fetch every side scan that is ready on Colab (west, east, back, front with low, up, real) and map it, 3 cores, 7 GB. The scan file is deleted after mapping
# (20 MB each, it can be traced again). Usage: tools/colab_maps_sides.sh <seconds to keep going>     maps -> data/colab_sides/
cd "$(dirname "$0")/.."; mkdir -p data/colab_sides results/oneside/around; L=results/oneside/around; END=$(( $(date +%s) + ${1:-60} ))
export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 OMP_NUM_THREADS=1 WALK_Y=-1.8 L
one() { m=$1; v=$2; o=data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin; c=A_bnd_h_${m}_v$v; f=data/oneside/walk_$c.npz
  [ -s $f ] || timeout 180 colab download -s clew /content/clew/$f $f >/dev/null 2>&1 || { rm -f $f; return; }
  cap() { systemd-run --user --scope -q -p MemoryMax=3500M -p MemorySwapMax=0 nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore "$@"; }
  cap sim/lab/split_rows.py $f > $L/map_${v}_$m.log 2>&1
  CASES=$(ls data/oneside/walk_${c}_p*.npz | sed -E 's#.*/walk_(.*)\.npz#\1#' | paste -sd,)
  VILLA=$v CF=0.3 REPEAT=1 VCONS=1 STRIP=1 CASES=$CASES OUTTAG=_h_$m cap sim/lab/surface_spray.py >> $L/map_${v}_$m.log 2>&1 && cp app/data/spray_${v}_h_${m}_cf0.3_rep.bin $o && echo "$(date +%T) $v $m mapped" || echo "$(date +%T) $v $m MAP FAILED: $(tail -1 $L/map_${v}_$m.log | cut -c1-150)"
  rm -f data/oneside/walk_${c}_p*.npz $f; }
export -f one
while [ $(date +%s) -lt $END ]; do
  timeout 40 colab ls -s clew /content/clew/data/oneside 2>/dev/null | grep -oE 'walk_A_bnd_h_(west|east|back|front)(low|upfoot|up|real|foot)?_vG[0-9]+\.npz' | sort -u | sed -E 's/walk_A_bnd_h_(.*)_v(G[0-9]+)\.npz/\1 \2/' | while read m v; do [ -s data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin ] || echo "$m $v"; done | xargs -r -P 2 -L 1 bash -c 'one $0 $1'
  [ $(df --output=avail /home | tail -1) -lt 1200000 ] && { echo "DISK UNDER 1.2 GB, stopping"; exit 1; }
  echo "$(date +%T) $(ls data/colab_sides | wc -l) maps"; sleep 20
done
