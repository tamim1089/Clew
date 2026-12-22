# Outside echoes on the new G501 back scan: levels by depth before and after removal. Stops if the scan is an old one.
cd /content/clew; export VILLA=G501 HARD=1 SIDE=back OMP_NUM_THREADS=4; O=/content/out/results/oneside/around/echo5/band; mkdir -p $O
for k in back_s600000 back_s2000000; do S=data/oneside/walk_A_bnd_h_back_vG501_${k#back_}.npz
python3 - $S <<'P' || continue
import sys, os, time, numpy as np
p = sys.argv[1]
if not os.path.exists(p): print("no scan", p); sys.exit(1)
z = np.load(p); print(p, time.ctime(os.path.getmtime(p)), {q: str(z[q]) for q in ("rays", "edge_fix", "ray_share", "seams") if q in z.files}, "distance", -np.median(z["tx"][:, 1])); sys.exit(0 if "seams" in z.files and str(z["seams"]) == "1" else 1)
P
python3 -W ignore sim/lab/echo5_dump.py $S $O/dump_G501_$k.npz && python3 -W ignore sim/lab/echo5c_band.py $O/dump_G501_$k.npz back | tee $O/G501_$k.txt; ls -la $O; done
