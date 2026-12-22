# cost of one place (one per side) and what the cut to the strongest paths loses, at 4 and 8 million rays; own frozen copy
X=/content/p4r/frozen_cost; rm -rf $X; mkdir -p $X/data/oneside; cp -r /content/clew/sim $X/; for d in /content/clew/*; do b=$(basename $d); [ $b = sim ] || [ $b = data ] || ln -s $d $X/$b; done
cd $X; md5sum sim/walk.py sim/seams.py sim/seam_rays.py sim/ray_share.py sim/edge_fix.py sim/villa.py sim/villa_real.py sim/lab/people_v4_paths.py; nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 FLOOR=0 ONE=1 TOP=300 NB=8 OUTDIR=/content/p4r/cost
for r in 4000000 8000000; do echo "RAYS $r"; RAYS=$r timeout 1500 python3 -W ignore sim/lab/people_v4_paths.py; ls -l $OUTDIR/smoke.npz; done; echo END
