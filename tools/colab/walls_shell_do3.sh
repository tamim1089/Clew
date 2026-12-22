# walls agent: library for walls_shell_<step>.sh. Traces the visible shell of G503 in a folder of its own, settings as tools/colab/jobs.py, each side stands in line for the card. Simulated.
set -e; D=/content/walls_shell; mkdir -p $D/sim $D/data/oneside $D/logs
for q in sim data/oneside; do [ "$(readlink -f $D/$q)" = "$D/$q" ] || { echo "$q leads elsewhere, stopped"; exit 1; }; done
cp -r /content/clew/sim/. $D/sim/; [ -s $D/data/oneside/hollow_G503_hollow.npz ] || [ ! -s /content/clew/data/oneside/hollow_G503_hollow.npz ] || cp /content/clew/data/oneside/hollow_G503_hollow.npz $D/data/oneside/; cd $D; sha256sum sim/walk_hollow.py sim/lab/around_hollow.py sim/lab/bare_house.py | cut -c1-16,65-
export S_FIX=1 EDGE_MIX=2 TX_PER_TRACE=1 SPEC_TABLE=268435456 MAX_PATHS=8388608 PYTHONPATH=$D/sim:$D/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 OMP_NUM_THREADS=2 VILLA=G503 LOCK=/content/gpu_test.lock
free() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }; export -f free
O=/content/out/results/oneside/around/profile_shell; mkdir -p $O
# trace <kind> <side> <log name>: one turn on the card
trace() { export KIND=$1 SIDE=$2 L=$D/logs/$3.log NEED=6000 HOLLOW=1; [ $1 = errors ] && export HOLLOW=0; [ $2 = front ] && export NEED=12500 WALK_Y=-1.8 PASSES="row1:2.0,2.3;row2:2.9,3.2"; local r i
  for i in $(seq 40); do r=0
    flock -w 2400 -E 75 $LOCK bash -c 'for k in 1 2 3; do [ "$(free)" -ge $NEED ] && break; sleep 10; done; [ "$(free)" -ge $NEED ] || exit 76; date > $L; s=$(date +%s); timeout 3000 python3 -W ignore sim/lab/bare_house.py $KIND $SIDE >> $L 2>&1 || exit 1; echo "on the card $(($(date +%s) - s)) s, free before $(free) MiB" >> $L' || r=$?
    [ $r = 0 ] && { head -2 $L | cut -c1-300; tail -4 $L; date; return 0; }
    if [ $r != 75 ] && [ $r != 76 ]; then tail -8 $L; echo "$1 $2 failed, code $r"; return 1; fi; echo "$1 $2 try $i: code $r (75 lock, 76 memory)"; sleep 20
  done; echo "$1 $2: no room"; return 1; }
bring() { cp data/oneside/small/SHELL_$1_*_G503_$2.npz $D/ && for f in $D/SHELL_$1_*_G503_$2.npz; do cp $f $O/tmp_$(basename $f) && mv $O/tmp_$(basename $f) $O/$(basename $f); done; }
