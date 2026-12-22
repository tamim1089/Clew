#!/bin/bash
# Villas with walls close to the outer walls (G301 on) and with corridors (G311 on): soft maps, street maps, one score with the frozen version 3. Usage: tools/close_walls.sh <seconds to keep going>
cd "$(dirname "$0")/.."; END=$(( $(date +%s) + $1 )); O=results/oneside/around/v3/close; mkdir -p $O
want=$(grep -m1 -oE 'lines.py [0-9a-f]{16}' results/oneside/around/v3/PREDICTIONS_close_walls.md | cut -c10-)
while [ $(date +%s) -lt $END ]; do left=0
  for v in G301 G302 G303 G304 G305 G306 G311 G312 G313 G314 G325 G326 G327 G328; do [ -s $O/$v.npz ] && continue; left=1
    n=$(ls data/colab_sides/spray_${v}_h_{west,east,back}_cf0.3_rep.bin 2>/dev/null | wc -l); [ $n = 3 ] || continue
    [ $(df --output=avail /home | tail -1) -lt 1400000 ] && { echo "$(date +%T) disk under 1.4 GB, waiting"; break; }
    MAPS="west east back" JOBS=2 RPX=0 STX=0 VCX=0 CFX=0 CF_LABEL=0.3 tools/err_sides.sh soft0 0 0 0 $v; tools/colab_maps.sh $v
    [ $(ls data/err/soft0/spray_${v}_h_{west,east,back}_cf0.3_rep.bin data/colab/spray_${v}_h_{pole,boom}_cf0.3_rep.bin 2>/dev/null | wc -l) = 5 ] || { echo "$(date +%T) $v not all maps yet"; continue; }
    [ "$(sha256sum sim/lab/lines.py | cut -c1-16)" = "$want" ] || { echo "lines.py changed, stopping"; exit 1; }
    HARD=1 VILLA=$v PYTHONPATH=sim:sim/lab tools/slot.sh .venv/bin/python -W ignore sim/lab/close_walls.py $O/$v.npz && echo "$(date +%T) $v scored" && rm -f data/err/raw/walk_A_bnd_h_*_v$v.npz data/oneside/walk_A_bnd_h_{pole,boom}_v$v.npz
  done; [ $left = 0 ] && exit 0; sleep 30; done
