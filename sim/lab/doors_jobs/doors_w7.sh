cd /content/clew; export HARD=1 OMP_NUM_THREADS=3 PYTHONPATH=sim:sim/lab VILLA=G501; O=/content/out/results/oneside/around/things5
python3 -c "
import numpy as np
for s in ('west','east','back'):
  for k in ('','foot','low'): z=np.load(f'data/oneside/walk_A_bnd_h_{s}{k}_vG501.npz'); print(s+k,'rays',z['rays'] if 'rays' in z else '?')"
for a in "1 1" "1 0" "0 0"; do set -- $a; echo "== JOINT=$1 NOISE=$2"; date +%T; JOINT=$1 NOISE=$2 nice -n 10 python3 -W ignore sim/lab/doors6_wall.py data/oneside $O/solve_G501_true_j$1n$2.json; done; date +%T; echo END
