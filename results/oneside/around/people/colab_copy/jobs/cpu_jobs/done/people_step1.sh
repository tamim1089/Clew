# step 1: one place a side with the cheap recipe, time per call (build and run); then all 8 antennas on the west side for the neighbour rule. New joints form, 5 GB at most, no lock (lead, until told)
exec 9>/content/p4r/step1.lock; flock -n 9 || { echo "a second copy, stopped"; exit 0; }
X=/content/p4r/frozen_step1; rm -rf $X; mkdir -p $X/data/oneside; cp -r /content/clew/sim $X/; for d in /content/clew/*; do b=$(basename $d); [ $b = sim ] || [ $b = data ] || ln -s $d $X/$b; done; cd $X; cp /content/cap/joints_card.py sim/joints.py; md5sum sim/joints.py sim/walk.py
export HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 PYTHONPATH=$X/sim:$X/sim/lab OMP_NUM_THREADS=2 VILLA=G501 SPEC_TABLE=134217728 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 MAX_PATHS=2240000 NA=1 NB=16 FLOOR=0
( while sleep 1; do nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits; done ) > /content/p4r/mem.txt & M=$!
KH=1 ONE=1 OUTDIR=/content/p4r/step1a python3 -W ignore sim/lab/people_v4_paths.py & p=$!; wait $p; echo "most card memory of this run: $(awk -F, -v p=$p '$1==p && $2>m{m=$2} END{print m}' /content/p4r/mem.txt) MiB"
ONE=3 ANTS=0,1,2,3,4,5,6,7 NSPOT=0 OUTDIR=/content/p4r/step1b python3 -W ignore sim/lab/people_v4_paths.py; kill $M
nice -n 10 python3 -W ignore sim/lab/people_v4_shift.py /content/p4r/step1b/smoke.npz; echo END
