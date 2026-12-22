# Stops my own first test (by process id), then the short test of H_hollow again with the fast version. G501 back, walk from 2 to 5 m, settings of the scan queue.
cd /content/clew; for p in $(pgrep -f "reality_hollow.sh") $(pgrep -f "around_hollow.py"); do echo "stop $p: $(tr '\0' ' ' < /proc/$p/cmdline)"; kill $p; done; sleep 2
export VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 DEPTH=8 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=$(cat /content/rays 2>/dev/null || echo 4000000) ONLYX=2,5 PYTHONPATH=/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile; mkdir -p $O; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; echo "rays $RAYS pass $RAY_PASS"; ls data/oneside/hollow_*
for k in 1 0 1; do HOLLOW=$k OUTX=_hol$k python3 -W ignore sim/lab/around_hollow.py trace back 2>&1 | tail -3; done
python3 -W ignore sim/lab/hollow_gain.py data/oneside/walk_A_bnd_h_back_vG501_hol1.npz back | tee $O/hollow_gain.txt
rm -f data/oneside/walk_A_bnd_h_back_vG501_hol[012].npz; rm -rf data/oneside/scene_A_bnd_vG501_around_back_hol[012]*; echo END
