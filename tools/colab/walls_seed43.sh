# On Colab, through tools/colab/job.sh, by the walls agent: second look at G503 back with SEED=43, all else as tools/colab/jobs.py. Works in /content/walls_seed43, a folder of its own with real data folders (captest/data is a link into the farm's data, found 12:03), so the farm's scan can not be overwritten. HOLLOW=0. Simulated.
set -e; mkdir -p /content/walls_seed43/sim /content/walls_seed43/data/oneside /content/walls_seed43/results/oneside/around/profile
for q in data/oneside results/oneside/around/profile sim; do [ "$(readlink -f /content/walls_seed43/$q)" = "/content/walls_seed43/$q" ] || { echo "$q leads to $(readlink -f /content/walls_seed43/$q), stopped"; exit 1; }; done; first=$(stat -c "%i %Y %s" /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz)
[ -s /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz ] || { echo "first look not there, stopped"; exit 1; }
python3 -c "import numpy as np; q = np.load('/content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz'); assert 's_fix' in q and str(q['s_fix']) == '1' and all(k in q and str(q[k]) == v for k, v in (('edge_mix', '2'), ('joints', '1'), ('rim_pairs', '1'), ('edge_tones', '1'), ('hollow_rims', '1'), ('short_bounces', '1'), ('spec_table', '268435456'))) and int(q['rays']) == 8000000, 'first look has other settings, stopped'"
cp -r /content/clew/sim/. /content/walls_seed43/sim/; cd /content/walls_seed43; date
sha256sum sim/walk.py sim/walk_hollow.py sim/villa.py sim/villa_real.py sim/villa_hard.py sim/edge_fix.py sim/seams.py sim/s_fix.py sim/edge_mix.py sim/joints.py sim/rim_pairs.py sim/hollow.py sim/lab/around.py sim/lab/around_hollow.py sim/lab/scan_small.py | cut -c1-16,65-
stat -c "%y %n" /content/clew/sim/walk_hollow.py /content/clew/sim/lab/around_hollow.py /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz; echo "farm rays $(cat /content/rays) pass $(cat /content/ray_pass 2>/dev/null)"
export S_FIX=1 EDGE_MIX=2 SEED=43 HOLLOW=0 TX_PER_TRACE=1 SPEC_TABLE=268435456 MAX_PATHS=8388608 PYTHONPATH=/content/walls_seed43/sim:/content/walls_seed43/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 OMP_NUM_THREADS=2 VILLA=G503 SIDE=back
# Wait for 6 GB free without the lock, take the lock only if it is free at once, look at the memory again, else back to waiting.
export NEED=6000 LOCK=/content/gpu_test.lock; free() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }; export -f free; traced=0; date
for i in $(seq 240); do
  if [ "$(free)" -ge $NEED ]; then
    r=0; flock -n -E 75 $LOCK bash -c '[ "$(free)" -ge $NEED ] || exit 76; date; exec python3 -W ignore sim/lab/around_hollow.py trace back' > /content/walls_seed43/seed43_trace.log 2>&1 || r=$?
    if [ $r = 0 ]; then traced=1; break; fi
    if [ $r != 75 ] && [ $r != 76 ]; then tail -5 /content/walls_seed43/seed43_trace.log; echo "trace failed, code $r"; exit 1; fi
  fi; sleep 10
done
[ $traced = 1 ] || { echo "no room on the card or lock taken for 40 minutes, not traced"; exit 1; }; tail -5 /content/walls_seed43/seed43_trace.log
python3 -W ignore sim/lab/scan_small.py back
python3 - <<'P'
import numpy as np
a, b = np.load("/content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz"), np.load("/content/walls_seed43/data/oneside/walk_A_bnd_h_back_vG503.npz")
for k in ("s_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "hollow_rims", "short_bounces", "rays", "ray_share", "seams", "edge_fix", "spec_table", "tx_per_trace", "dist", "fb_db"): print(k, a[k], b[k], "same" if str(a[k]) == str(b[k]) else "DIFFERENT")
print("same antenna places", a["tx"].shape == b["tx"].shape and np.allclose(a["tx"], b["tx"]) and np.allclose(a["rx"], b["rx"]), "| identical signal (would mean the seed did nothing)", a["H"].shape == b["H"].shape and np.array_equal(a["H"], b["H"]))
for q in (a, b): p = q["paths_wanted"]; print("paths wanted at most", p[:, 0].max(), "windows with a full list at the end", int((p[-1:, 0] >= p[-1:, 1]).sum()), "of", len(p))
P
o=/content/out/results/oneside/around/profile_seed43; mkdir -p $o; cp results/oneside/around/profile/G503_back.npz $o/tmp_G503_back.npz; mv $o/tmp_G503_back.npz $o/G503_back.npz; date
[ "$first" = "$(stat -c "%i %Y %s" /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz)" ] && echo "first look untouched" || echo "WARNING: first look has changed"
