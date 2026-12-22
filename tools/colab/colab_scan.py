# Runs on the Colab GPU: pole and boom scans for the villas given, one at a time, timed. Settings match PC 1's night.sh.
import os, sys, subprocess, time
os.chdir("/content/clew"); env = dict(os.environ, PYTHONPATH="/content/clew/sim", HARD="1", FB_DB=os.environ.get("FB", "20"), ELEMENT="tr38901", DIFFRACTION="1", RAYS=os.environ.get("RAYS", "200000"), DEPTH="8"); bad = 0
for v in sys.argv[1:]:
    for m, y, p in (("pole", "-3.0", "row1:2.6,2.85"), ("boom", "-1.8", "row1:2.0,2.3;row2:2.9,3.2" if int(v[1:]) > 400 else "row1:2.0,2.3;row2:2.55,2.8")):
        tag = f"_h_{m}_v{v}"; out = f"data/oneside/walk_A_bnd{tag}.npz"
        if os.path.exists(out): continue
        t = time.time(); r = subprocess.run([sys.executable, "-W", "ignore", "sim/walk_hollow.py", "run", "A_bnd"], env=dict(env, VILLA=v, WALK_Y=y, PASSES=p, TAG=tag), capture_output=True, text=True)
        bad += r.returncode != 0; print(v, m, "ok" if r.returncode == 0 else "FAILED " + r.stderr[-300:], f"{time.time()-t:.0f} s", flush=True)
sys.exit(bad)
