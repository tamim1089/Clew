# On Colab, through tools/colab/job.sh, by the walls agent: second look at G503 back with SEED=43, all else as tools/colab/jobs.py. Works in /content/walls_seed43, a folder of its own with real data folders (captest/data is a link into the farm's data, found 12:03), so the farm's scan can not be overwritten. HOLLOW=0. Simulated.
set -e; mkdir -p /content/walls_seed43/sim /content/walls_seed43/data/oneside /content/walls_seed43/results/oneside/around/profile
for q in data/oneside results/oneside/around/profile sim; do [ "$(readlink -f /content/walls_seed43/$q)" = "/content/walls_seed43/$q" ] || { echo "$q leads to $(readlink -f /content/walls_seed43/$q), stopped"; exit 1; }; done; first=$(stat -c "%i %Y %s" /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz)
[ -s /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz ] || { echo "first look not there, stopped"; exit 1; }
python3 -c "import numpy as np; q = np.load('/content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz'); assert 's_fix' in q and str(q['s_fix']) == '1' and all(k in q and str(q[k]) == v for k, v in (('edge_mix', '2'), ('joints', '1'), ('rim_pairs', '1'), ('edge_tones', '1'), ('hollow_rims', '1'), ('short_bounces', '1'), ('spec_table', '268435456'))) and int(q['rays']) == 8000000, 'first look has other settings, stopped'"
cp -r /content/clew/sim/. /content/walls_seed43/sim/; cd /content/walls_seed43; date
sha256sum sim/walk.py sim/walk_hollow.py sim/villa.py sim/villa_real.py sim/villa_hard.py sim/edge_fix.py sim/seams.py sim/s_fix.py sim/edge_mix.py sim/joints.py sim/rim_pairs.py sim/hollow.py sim/lab/around.py sim/lab/around_hollow.py sim/lab/scan_small.py | cut -c1-16,65-
stat -c "%y %n" /content/clew/sim/walk_hollow.py /content/clew/sim/lab/around_hollow.py /content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz; echo "farm rays $(cat /content/rays) pass $(cat /content/ray_pass 2>/dev/null)"
export S_FIX=1 EDGE_MIX=2 SEED=43 HOLLOW=0 TX_PER_TRACE=1 SPEC_TABLE=268435456 MAX_PATHS=8388608 PYTHONPATH=/content/walls_seed43/sim:/content/walls_seed43/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAY_PASS=0.8 RAYS=8000000 DEPTH=8 OMP_NUM_THREADS=2 VILLA=G503 SIDE=back
# Six parts of 3.2 m of walk (same 0.4 m windows as the farm), each stands in line for the lock and gives it back. A part that is there already is not traced again.
export NEED=6000 LOCK=/content/gpu_test.lock; free() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }; export -f free; date
for p in 0:-1.7,1.5 1:1.5,4.7 2:4.7,7.9 3:7.9,11.1 4:11.1,14.3 5:14.3,17.5; do
  export OUTX=_seed43p${p%%:*} ONLYX=${p#*:}; f=/content/walls_seed43/data/oneside/walk_A_bnd_h_back_vG503$OUTX.npz; [ -s $f ] && { echo "part $p there"; continue; }; t=0
  for i in $(seq 20); do
    r=0; flock -w 2400 -E 75 $LOCK bash -c 'for k in 1 2 3; do [ "$(free)" -ge $NEED ] && break; sleep 10; done; [ "$(free)" -ge $NEED ] || exit 76; date; exec timeout 900 python3 -W ignore sim/lab/around_hollow.py trace back' > /content/walls_seed43/part.log 2>&1 || r=$?
    if [ $r = 0 ]; then t=1; break; fi
    if [ $r != 75 ] && [ $r != 76 ]; then tail -5 /content/walls_seed43/part.log; echo "part $p failed, code $r"; exit 1; fi; echo "part $p try $i: code $r (75 lock, 76 memory)"; sleep 20
  done
  [ $t = 1 ] || { echo "no room for part $p, stopped"; exit 1; }; tail -1 /content/walls_seed43/part.log; date
done; unset OUTX ONLYX
python3 - <<'P'
import numpy as np
D = "/content/walls_seed43/data/oneside/walk_A_bnd_h_back_vG503"; a = np.load("/content/clew/data/oneside/walk_A_bnd_h_back_vG503.npz"); L = [np.load(f"{D}_seed43p{k}.npz") for k in range(6)]; key = lambda q: [tuple(np.round(np.r_[t, r], 4)) for t, r in zip(q["tx"], q["rx"])]
where = {k: i for i, k in enumerate(k_ for q in L for k_ in key(q))}; o = [where[k] for k in key(a)]; assert len(where) == len(o) == sum(len(q["tx"]) for q in L), "parts do not cover the walk exactly once"
for k in L[0].files:
    if k not in ("H", "tx", "rx", "paths_wanted", "H_hollow"): assert all(str(q[k]) == str(L[0][k]) for q in L), k
z = {k: L[0][k] for k in L[0].files}; z.update({k: np.concatenate([q[k] for q in L])[o] for k in ("H", "tx", "rx")}, paths_wanted=np.concatenate([q["paths_wanted"] for q in L])); assert "H_hollow" not in z; np.savez(D + ".tmp.npz", **z); import os; os.replace(D + ".tmp.npz", D + ".npz"); print("joined", len(o), "pairs")
P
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

echo END
