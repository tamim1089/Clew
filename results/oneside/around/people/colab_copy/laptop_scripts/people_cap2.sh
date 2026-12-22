# was the path list of my ray tests cut at 1,000,000 a sender? frozen copy of the RAY_PASS test plus the new walk.py
exec 9>/content/p4r/cap2.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
echo "old copies alive:"; pgrep -af "people_cap.sh|frozen_cap/"; while pgrep -f "people_cap.sh" >/dev/null; do sleep 3; done
X=/content/p4r/frozen_cap2; rm -rf $X; cp -a /content/p4r/frozen_pass $X && cp /content/clew/sim/lab/people_walk_count.py $X/sim/walk.py; cp /content/clew/sim/lab/people_v4_{paths,rays}.py $X/sim/lab/ || { echo "copy failed"; echo END; exit 1; }
cd $X; md5sum sim/walk.py sim/ray_share.py; md5sum sim/walk.py | grep -q ^fb369f16 || { echo "wrong walk.py"; echo END; exit 1; }
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 RAY_SHARE=1 SEED=42; o=/content/p4r/cap2; rm -rf $o; mkdir -p $o
r() { RAY_PASS=$1 RAYS=${2}000000 DEPTH=$3 RB=$4 MAX_PATHS=$5 PATH_RETRY=$6 timeout 900 python3 -W ignore sim/lab/people_v4_rays.py $o/p$1_${2}M_d$3_rb$4_$7.npz || echo "FAILED $*"; }
r 0.5 8 6 8 1000000 0 old; r 0.5 8 6 8 2000000 1 room; r 0.5 8 6 16 2000000 1 room; r 0.5 16 6 8 2000000 1 room; r 0.8 4 12 8 2000000 1 room; r 0.8 4 12 16 2000000 1 room
echo "OLD (cut at 1,000,000) and others against 8 million with room"; python3 -W ignore sim/lab/people_v4_rays.py compare $o/p0.5_8M_d6_rb8_room.npz $o/p0.5_8M_d6_rb8_old.npz $o/p0.5_8M_d6_rb16_room.npz; echo "16 million old run against 16 million with room"; python3 -W ignore sim/lab/people_v4_rays.py compare $o/p0.5_16M_d6_rb8_room.npz /content/p4r/d/p0.5_16M_d6_s42.npz; echo END
