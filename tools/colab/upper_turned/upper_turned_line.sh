# upper agent: second walk, G502 west, antennas turned to the neighbour, 3.3 to 7.7 m along, 2.0/2.3 m row, settings as tools/colab/jobs.py. One short scan (lead: at most 6 minutes on the card), own folder, after front G505. Simulated.
set -e; D=/content/upper_turned; mkdir -p $D/sim $D/data/oneside $D/results
for q in sim data/oneside; do [ "$(readlink -f $D/$q)" = "$D/$q" ] || { echo "$q leads elsewhere, stopped"; exit 1; }; done
export LOCK=/content/gpu_test.lock NEED=6000; free() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }; export -f free; date; ok=0
for i in $(seq 360); do [ -s /content/clew/data/oneside/walk_A_bnd_h_boom_vG505.npz ] && { ok=1; break; }; sleep 10; done; [ $ok = 1 ] || { echo "front G505 not home after an hour, not traced"; exit 1; }; echo "front G505 is through"; date
cp -r /content/clew/sim/. $D/sim/; cd $D; sha256sum sim/walk_hollow.py sim/villa_real.py sim/lab/around_hollow.py sim/lab/around_turned.py | cut -c1-16,65-
export S_FIX=1 EDGE_MIX=2 HOLLOW=1 TX_PER_TRACE=1 SPEC_TABLE=268435456 MAX_PATHS=8388608 PYTHONPATH=$D/sim:$D/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 OMP_NUM_THREADS=2 VILLA=G502 SIDE=west ONLYX=3.2,7.4
# My own first job only tried the lock every 10 s and lost to those standing in line. End it (own script, checked by name), then stand in line too.
for p in $(pgrep -f "^bash /content/cpu_jobs/done/upper_turned_west.sh$"); do echo "ending my own waiting job $p"; kill $p; done; sleep 1
if pgrep -f "around_turned.py trace west" > /dev/null || [ -s $D/data/oneside/walk_A_bnd_h_west_vG502.npz ]; then echo "first job is tracing or done, nothing more to do, stopped"; exit 0; fi
t=0
for i in $(seq 20); do
  r=0; flock -w 2400 -E 75 $LOCK bash -c 'for k in 1 2 3; do [ "$(free)" -ge $NEED ] && break; sleep 10; done; [ "$(free)" -ge $NEED ] || exit 76; date; exec timeout 360 python3 -W ignore sim/lab/around_turned.py trace west' > $D/trace.log 2>&1 || r=$?
  if [ $r = 0 ]; then t=1; break; fi
  if [ $r != 75 ] && [ $r != 76 ]; then tail -5 $D/trace.log; echo "trace failed, code $r"; exit 1; fi; echo "try $i: code $r (75 lock, 76 memory)"; sleep 20
done
[ $t = 1 ] || { echo "no room or lock taken for 40 minutes, not traced"; exit 1; }; tail -3 $D/trace.log
o=/content/out/results/oneside/around/turned; mkdir -p $o; cp data/oneside/walk_A_bnd_h_west_vG502.npz $o/tmp_G502_west_raw.npz; mv $o/tmp_G502_west_raw.npz $o/G502_west_raw.npz; ls -la $o; date; echo END
