for p in $(pgrep -f "cpu_jobs/done/reality_seam.sh"; pgrep -f "sim/lab/around_seam.py"); do echo "pid $p: $(tr '\0' ' ' < /proc/$p/cmdline)"; kill $p; done; sleep 2; pgrep -af "around_seam|reality_seam" || echo none left
ls -la /content/clew/sim/ray_share.py /content/clew/data/oneside/*vG501*; python3 - <<'P'
import numpy as np, glob
for q in sorted(glob.glob("/content/clew/data/oneside/walk_*vG501*.npz")):
    z = np.load(q); print(q.split("walk_")[1], "edge", z["edge_fix"] if "edge_fix" in z else "-", "ray_share", z["ray_share"] if "ray_share" in z else "not in file", "rays", z["rays"] if "rays" in z else "-")
P
