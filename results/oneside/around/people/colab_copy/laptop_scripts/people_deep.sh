# depth and share through walls, with enough room for all paths; frozen copy of the RAY_PASS test plus the new walk.py
exec 9>/content/p4r/deep.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
echo "old copies alive:"; pgrep -af "people_cap.sh|frozen_cap/"; while pgrep -f "people_cap.sh" >/dev/null; do sleep 3; done
X=/content/p4r/frozen_deep; rm -rf $X; cp -a /content/p4r/frozen_pass $X && cp /content/clew/sim/lab/people_walk_count.py $X/sim/walk.py; cp /content/clew/sim/lab/people_v4_{paths,rays}.py $X/sim/lab/ || { echo "copy failed"; echo END; exit 1; }
cd $X; md5sum sim/walk.py sim/ray_share.py; md5sum sim/walk.py | grep -q ^fb369f16 || { echo "wrong walk.py"; echo END; exit 1; }
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 RAY_SHARE=1 SEED=42; o=/content/p4r/e; rm -rf $o; mkdir -p $o
r() { RAY_PASS=$1 RAYS=${2}000000 DEPTH=$3 SEED=$4 RB=8 MAX_PATHS=1500000 timeout 1200 python3 -W ignore sim/lab/people_v4_rays.py $o/p$1_${2}M_d$3_s$4.npz || echo "FAILED $*"; }
r 0.5 16 8 42; r 0.7 16 8 42; r 0.8 16 8 42; r 0.8 16 12 7; r 0.5 8 8 42; r 0.7 8 8 42; r 0.8 8 8 42; r 0.9 8 8 42; r 0.8 4 8 42; r 0.8 8 8 7
cp /content/p4r/d/*_d6_*.npz $o/; cp /content/p4r/cap2/p0.8_4M_d12_rb8_room.npz $o/; python3 -W ignore sim/lab/people_v4_rays.py union $o/*.npz; echo END
