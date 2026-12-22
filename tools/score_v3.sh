#!/bin/bash
# Version 3 of the wall rule on test villas, each scored once, as soon as its side and foot maps are in. Usage: tools/score_v3.sh <seconds> G111 G112 ...
# -> results/oneside/around/v3/<villa>.v3 (frozen lines.py), next to version 2 in results/oneside/around/held/<villa>.v2
cd "$(dirname "$0")/.."; END=$(($(date +%s) + $1)); shift; O=results/oneside/around/v3; export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 OMP_NUM_THREADS=1
while [ $(date +%s) -lt $END ]; do left=0
  for v in "$@"; do [ -s $O/$v.v3 ] && continue; left=1; n=0; for m in west east back westfoot eastfoot backfoot frontfoot; do [ -s data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin ] && n=$((n + 1)); done; [ $n = 7 ] || continue
    [ "$(sha256sum sim/lab/lines.py | cut -c1-16) $(sha256sum sim/lab/house_plan3.py | cut -c1-16)" = "$(grep -oE 'lines.py [0-9a-f]{16}' $O/PREDICTIONS_G111_G120.md | cut -c10-) $(grep -oE 'house_plan3.py [0-9a-f]{16}' $O/PREDICTIONS_G111_G120.md | cut -c16-)" ] || { echo "$(date +%T) frozen files changed, stopped"; exit 1; }
    MAPS="west east back" JOBS=3 RPX=0 STX=0 VCX=0 CFX=0 CF_LABEL=0.3 tools/err_sides.sh soft0 0 0 0 $v > /dev/null 2>&1; k=$(ls data/err/soft0/spray_${v}_h_{west,east,back}_cf0.3_rep.bin 2>/dev/null | wc -l); [ $k = 3 ] || { echo "$(date +%T) $v only $k soft maps"; continue; }
    VILLA=$v nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/lines.py data/colab data/colab_sides data/err/soft0 > $O/$v.tmp && mv $O/$v.tmp $O/$v.v3 && echo "$(date +%T) $v scored with version 3"; done
  [ $left = 0 ] && break; sleep 20; done
