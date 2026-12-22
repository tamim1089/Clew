# Short test of H_hollow: G501 back, walk from 2 to 5 m, settings of the scan queue. Own files only.
cd /content/clew; export VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 DEPTH=8 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=$(cat /content/rays 2>/dev/null || echo 4000000) ONLYX=2,5 PYTHONPATH=/content/clew/sim:/content/clew/sim/lab
md5sum sim/walk.py sim/seams.py sim/lab/around.py; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; echo "rays $RAYS pass $RAY_PASS"
mkdir -p /content/out/results/oneside/around/profile
HOLLOW=1 OUTX=_hol1 python3 -W ignore sim/lab/around_hollow.py trace back 2>&1 | tail -4
HOLLOW=1 OUTX=_hol2 python3 -W ignore sim/lab/around_hollow.py trace back 2>&1 | tail -4
HOLLOW=0 OUTX=_hol0 python3 -W ignore sim/lab/around_hollow.py trace back 2>&1 | tail -4
for k in 1 2; do python3 -W ignore sim/lab/hollow_gain.py data/oneside/walk_A_bnd_h_back_vG501_hol$k.npz back | tee /content/out/results/oneside/around/profile/hollow_gain_$k.txt; done
ls -la data/oneside/walk_A_bnd_h_back_vG501_hol*; rm -f data/oneside/walk_A_bnd_h_back_vG501_hol*.npz; rm -rf data/oneside/scene_A_bnd_vG501_around_back_hol*; echo END
