# upper agent: third list, G502: waits for the shell scans of the walls agent (read only), picks by the frozen rule, traces ten places. Card lock for one sender position at a time.
set -e; D=/content/upper_fake; O=/content/out/results/oneside/around/fake; P=/content/out/results/oneside/around/profile_shell; date
for i in $(seq 1440); do n=0; for s in west east back; do [ -s $P/SHELL_fair_slab_G502_$s.npz ] && n=$((n+1)); done; [ $n = 3 ] && break; sleep 10; done; [ $n = 3 ] || { echo "shell not home after 4 hours ($n of 3 sides), stopped"; exit 1; }
cp /content/clew/sim/lab/fake_spots3.py $D/sim/lab/; cd $D; sha256sum sim/lab/fake_spots3.py sim/lab/fake_paths.py sim/walk_hollow.py | cut -c1-16,65-; date
export LOCK=/content/gpu_test.lock S_FIX=1 EDGE_MIX=2 TX_PER_TRACE=1 SPEC_TABLE=268435456 MAX_PATHS=8388608 PYTHONPATH=$D/sim:$D/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 OMP_NUM_THREADS=2 VILLA=G502
SIDE=west nice -n 10 python3 -W ignore sim/lab/fake_spots3.py /content/clew/data/oneside $O/spots3_G502.json /content/walls_shell/data/oneside; sha256sum $O/spots3_G502.json
for s in west east back; do SIDE=$s timeout 5400 python3 -W ignore sim/lab/fake_paths.py /content/clew/data/oneside $O/spots3_G502.json $O/paths3 0 10; done; date; echo END
