"""Runs on the Colab machine: one house after the other, each split over many processes that share the card, because one process alone leaves it idle most of the time.
  python3 -u tools/colab/fast_scan.py <processes> "G501 front" "G504 front" "G502 front noin" "G502 front no_furn"      (third word: noin, or the name of a file in sim/lab/variants)   windows in results/neon/windows, whole scan in results/neon when all windows are there"""
import subprocess as s, sys, os, time, glob
W = int(sys.argv[1]); NWIN = 45                                            # more numbers than a side has windows: numbers that do not exist are never asked for
base = dict(os.environ, AIM="0.9", EVEN="0.8,0.5", UNION="2", SEED="42", ROWS="2.3,2.8", NEON_RAYS="8000000", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLCONFIGDIR="/tmp")
os.makedirs("log", exist_ok=True)
for job in sys.argv[2:]:
    v, side, *n = job.split(); n = n[0] if n else ""; tag = "_noin" if n == "noin" else f"_v_{n}" if n else ""; e = dict(base, NOINNER="1" if n == "noin" else "0", VARIANT="" if n == "noin" else n)
    if os.path.exists(f"results/neon/raw_hollow_{v}_{side}_far20_pole_back10{tag}.npz"): print(job, "is there"); continue
    t = time.time(); go = [sys.executable, "-u", "sim/lab/claude_far_windows.py", v, side]
    P = [s.Popen(go + [str(k) for k in range(w, NWIN, W)], env=e, stdout=open(f"log/{v}_{side}{tag}_{w}.txt", "w"), stderr=s.STDOUT) for w in range(W)]
    rc = [p.wait() for p in P]; n = len(glob.glob(f"results/neon/windows/{v}_{side}{tag}/w[0-9][0-9].npz")); print(f"{v} {side}{tag}: {n} windows, {time.time() - t:.0f} s, end codes {rc}", flush=True)
    q = s.run(go, env=e, capture_output=True, text=True); print("  " + (q.stdout + q.stderr).strip().splitlines()[-1][:200], f"| {time.time() - t:.0f} s in all", time.strftime("%H:%M:%S", time.gmtime(time.time() + 4 * 3600)), flush=True)
