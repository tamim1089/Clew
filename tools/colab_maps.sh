#!/bin/bash
# Fetch finished Colab scans and map them here, 3 cores, 7 GB. Usage: tools/colab_maps.sh G81 G82 ...   maps -> data/colab/spray_<v>_h_<m>_cf0.3_rep.bin
set -- $*   # zsh callers may pass all villas as one word
cd "$(dirname "$0")/.."; mkdir -p data/colab results/oneside/held/colab; L=results/oneside/held/colab
export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 OMP_NUM_THREADS=1
cap() { systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=0 taskset -c 0-2 nice -n 19 .venv/bin/python -W ignore "$@"; }
for v in "$@"; do for m in pole boom; do
  o=data/colab/spray_${v}_h_${m}_cf0.3_rep.bin; [ -s $o ] && continue; c=A_bnd_h_${m}_v$v; f=data/oneside/walk_$c.npz
  [ -s $f ] || timeout 180 colab download -s clew /content/clew/$f $f >/dev/null 2>&1 || { echo "$(date +%T) $v $m not ready"; continue; }
  cap sim/lab/split_rows.py $f > $L/map_${v}_$m.log 2>&1
  [ $m = pole ] && C=${c}_p2.6 || C=${c}_p2.0,${c}_p$(python3 -c 'print(f"{2.55:.1f}")')
  VILLA=$v CF=0.3 REPEAT=1 VCONS=1 STRIP=1 CASES=$C OUTTAG=_h_$m cap sim/lab/surface_spray.py >> $L/map_${v}_$m.log 2>&1 && cp app/data/spray_${v}_h_${m}_cf0.3_rep.bin $o && echo "$(date +%T) $v $m mapped" || { rm -f $f; echo "$(date +%T) $v $m MAP FAILED, scan removed to refetch"; } && : || echo "x $(tail -1 $L/map_${v}_$m.log | cut -c1-150)"
  rm -f data/oneside/walk_${c}_p*.npz
done; done
