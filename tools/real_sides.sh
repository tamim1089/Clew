#!/bin/bash
# Windows in the side and back walls and a neighbour's house 2 m behind each plot wall: the frozen plan rule on those scans against the same villas without them. Simulated.
# Only the scans at 2.0 to 2.8 m were traced with windows and neighbours. The foot-height and street maps are the plain ones in both columns, so the pair "nofoot" is the stricter test.
# Usage: tools/real_sides.sh G101 G102 ...     results -> results/oneside/around/real/<villa>.{plain,real,plain_nofoot,real_nofoot}
cd "$(dirname "$0")/.."; export O=results/oneside/around/real D=data/err/real PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 OMP_NUM_THREADS=1; mkdir -p $O $D
one() { v=$1; C=$PWD/data/colab_sides; for s in west east back; do f=$C/spray_${v}_h_${s}real_cf0.3_rep.bin; [ -s $f ] || { echo "$v $s: no map with windows"; return; }; ln -sf $f $D/spray_${v}_h_${s}_cf0.3_rep.bin; done
  for s in west east back front; do f=$C/spray_${v}_h_${s}foot_cf0.3_rep.bin; [ -s $f ] && ln -sf $f $D/ || echo "$v ${s}foot missing in both columns"; done
  p() { VILLA=$v nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore sim/lab/house_plan.py data/colab $1 0; }
  p data/colab_sides > $O/$v.plain && p $PWD/$D > $O/$v.real && FOOT=0 p data/colab_sides > $O/$v.plain_nofoot && FOOT=0 p $PWD/$D > $O/$v.real_nofoot || echo "$v FAILED"; }
export -f one; printf '%s\n' "$@" | xargs -P3 -I{} bash -c 'one {}'
for k in plain real plain_nofoot real_nofoot; do cat $O/G*.$k > $O/all.$k 2>/dev/null && echo "$k: $(python3 sim/lab/agg_plan.py $O/all.$k | tail -1)"; done
