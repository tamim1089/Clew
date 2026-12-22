# share of rays through a wall (RAY_PASS) and depth, 82 links of G501 back 7.5 m; frozen copy of ray test 3 plus the new ray_share.py
while pgrep -f p4r/frozen_cost >/dev/null || pgrep -f people_cost.sh >/dev/null; do sleep 5; done
X=/content/p4r/frozen_pass; rm -rf $X; cp -a /content/p4r/frozen $X; cp /content/clew/sim/ray_share.py $X/sim/; cp /content/clew/sim/lab/people_v4_{paths,rays}.py $X/sim/lab/
cd $X; md5sum sim/walk.py sim/seams.py sim/seam_rays.py sim/ray_share.py sim/edge_fix.py sim/villa.py sim/villa_real.py; md5sum sim/ray_share.py | grep -q ^ce9d6cf7 || { echo "ray_share.py is not the version with RAY_PASS"; echo END; exit 1; }
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 RAY_SHARE=1; o=/content/p4r/d; rm -rf $o; mkdir -p $o
r() { RAY_PASS=$1 RAYS=${2}000000 DEPTH=$3 SEED=$4 timeout 900 python3 -W ignore sim/lab/people_v4_rays.py $o/p$1_${2}M_d$3_s$4.npz || echo "FAILED $*"; }
r 0.5 16 6 42; r 0.5 16 6 7; for m in 1 2 4; do r 0.8 $m 6 42; r 0.9 $m 6 42; done; r 0.7 4 6 42; r 0.5 4 6 42; r 0.8 4 8 42; r 0.8 4 12 42; r 0.7 4 12 42; r 0.8 16 12 7
nice -n 10 python3 -W ignore sim/lab/people_v4_rays.py union $o/*.npz; echo END
