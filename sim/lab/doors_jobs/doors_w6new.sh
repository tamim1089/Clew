cd /content/clew; export HARD=1 OMP_NUM_THREADS=2 PYTHONPATH=sim:sim/lab; O=/content/out/results/oneside/around/things5; mkdir -p $O; n=0
for s in west east back; do for k in "" foot low; do f=data/oneside/walk_A_bnd_h_$s${k}_vG501.npz; [ -n "$(find $f -newermt '2026-12-22 04:53' 2>/dev/null)" ] && n=$((n+1)) && ls -la $f; done; done; echo "new side scans $n of 9"
if [ $n = 9 ]; then date +%T; VILLA=G501 nice -n 10 python3 -W ignore sim/lab/doors6_wall.py data/oneside $O/solve_G501_true.json && echo SCORED; date +%T; fi; echo END
