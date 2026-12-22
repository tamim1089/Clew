#!/bin/bash
# Score the frozen version 4 (and version 3) on changed maps of one villa. Usage: score4.sh <label> <strict folder> <soft folder> G42     -> results/oneside/around/reality/v4_<label>/<villa>.json
cd "$(dirname "$0")/../../../.."; T=$1 S=$2 F=$3 v=$4; O=results/oneside/around/reality; c=data/err/re_cache_$T; mkdir -p $c $O/v4_$T; export HARD=1 VILLA=$v PYTHONPATH=sim:sim/lab
for f in data/err/soft0/spray_${v}_h_*_cf0.3_rep.bin; do [ -e $F/$(basename $f) ] || ln -sf $PWD/$f $F/; done                 # scans that were not changed (foot, street) stay the clean ones
for m in westfoot eastfoot backfoot frontfoot; do [ -e $S/spray_${v}_h_${m}_cf0.3_rep.bin ] || ln -sf $PWD/data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin $S/; done
rm -f $c/$v.npz $c/grid_${v}_*; .venv/bin/python -W ignore sim/lab/lines4_cache.py data/pc1 $S $F $c && .venv/bin/python -W ignore - $c $F $O/v4_$T $v <<'PY'
import sys, lines4 as Q
c, F, out, v = sys.argv[1:5]; Q.SOFT = F; o = Q.Villa.__init__; Q.Villa.__init__ = lambda s, w, cache=c: o(s, w, cache); s = open("sim/lab/lines4_run.py").read(); sys.argv = ["lines4_run.py", out, v]; exec(compile(s, "sim/lab/lines4_run.py", "exec"), {"__name__": "__main__", "__file__": "sim/lab/lines4_run.py"})
PY
python3 -c "import json;d=json.load(open('$O/v4_$T/$v.json'));print('$(date +%T) $v $T [shown, real, drawn, wrong] v4',d['v4'],'v3',d['v3'],'v3+tidy',d['v3_tidy'])"
