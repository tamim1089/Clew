#!/bin/bash
# Keep the plans of G111 to G120: v3 and v2 as scored, and v3 without the foot maps (the baseline of the error test).
cd "$(dirname "$0")/../../../.."; O=results/oneside/around/real4/plans; export HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab
one() { v=$1; k=$2; case $k in v3) F=1; s=data/err/soft0;; v2) F=1; s=-;; b0) F=0; s=data/err/soft0;; esac; [ -s $O/${v}_$k.npz ] || FOOT=$F VILLA=$v tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_plan.py data/colab data/colab_sides $s $O/${v}_$k.npz; }; export -f one; export O
for k in v3 v2 b0; do for v in G{111..120}; do echo $v $k; done; done | xargs -P2 -L1 bash -c 'one "$@"' _ > results/oneside/around/real4/plans.log 2>&1
