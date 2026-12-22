# depth and share through walls, with enough room for all paths; frozen copy of the RAY_PASS test plus the new walk.py
exec 9>/content/p4r/table8.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
echo "old copies alive:"; pgrep -af "people_deep.sh|p4r/e/"; while pgrep -f "people_v4_rays.py" >/dev/null; do sleep 3; done
X=/content/p4r/frozen_table8; rm -rf $X; cp -a /content/p4r/frozen_pass $X && cp /content/clew/sim/lab/people_walk_count.py $X/sim/walk.py; cp /content/clew/sim/lab/people_v4_{paths,rays,same}.py $X/sim/lab/ || { echo "copy failed"; echo END; exit 1; }
cd $X; md5sum sim/walk.py sim/ray_share.py; md5sum sim/walk.py | grep -q ^fb369f16 || { echo "wrong walk.py"; echo END; exit 1; }
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 RAY_SHARE=1 SEED=42 SPEC_TABLE=134217728; o=/content/p4r/f ; mkdir -p $o
export NAR=1 RB=8 MAX_PATHS=1500000
r() { RAY_PASS=$1 RAYS=${2}000000 DEPTH=$3 SEED=$4 python3 -W ignore sim/lab/people_v4_rays.py $o/p$1_${2}M_d$3_s$4.npz & p=$!; top=0
 while kill -0 $p 2>/dev/null; do m=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F, -v p=$p '$1==p{print $2+0}'); [ "${m:-0}" -gt $top ] && top=$m; [ "${m:-0}" -gt 5120 ] && { echo "over 5 GB ($m MiB), stopped my own run $p"; kill $p; }; sleep 1; done; wait $p || echo "FAILED $*"; echo "   most card memory $top MiB"; }
r 0.8 8 8 42; r 0.5 8 8 42; r 0.7 8 8 42; r 0.8 8 12 42; r 0.8 8 8 7; r 0.5 8 8 7; r 0.7 8 8 7; r 0.9 8 8 42; r 0.8 4 8 42; r 0.7 4 8 42; r 0.5 4 8 42
echo "SAME RUN with 64 million slots (first) and 134 million (second)"; nice -n 10 python3 -W ignore sim/lab/people_v4_same.py /content/p4r/e/p0.5_16M_d8_s42.npz $o/p0.5_16M_d8_s42.npz; nice -n 10 python3 -W ignore sim/lab/people_v4_same.py /content/p4r/e/p0.8_8M_d8_s42.npz $o/p0.8_8M_d8_s42.npz
nice -n 10 python3 -W ignore sim/lab/people_v4_rays.py union $o/*.npz; echo END
