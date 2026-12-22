# Lynx: split pair against the front wall, on the card. First argument: folder with p4r_small.tgz, lynx_split_trace.py. Second: work folder. Prints END. UNTRIED.
set -e -o pipefail; IN=$(realpath $1); W=${2:-/content/lynx_split}; mkdir -p $W/new $W/out; [ -d $W/p4r/frozen_step2b ] || tar xzf $IN/p4r_small.tgz -C $W; X=$W/p4r/frozen_step2b
cp $IN/lynx_split_trace.py $W/new/; cd $X; echo "93fc39bb9b13c67e68c029b1f088c131  sim/walk.py" | md5sum -c --quiet
export PYTHONPATH=$W/new:$X/sim:$X/sim/lab HARD=1 NOPEOPLE=1 OMP_NUM_THREADS=2 FLOOR=0 SHORT_BOUNCES=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=32000000 DEPTH=8 MAX_PATHS=2240000
VILLA=G501 python3 -W ignore $W/new/lynx_split_trace.py $W/out | grep -v "paths a link"
