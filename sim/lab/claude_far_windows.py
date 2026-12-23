"""Claude: the far scan (claude_far_card.py, unchanged) with only the places two men with two antennas would use: same height, walked at 2.3 m and at 2.8 m, a stop every 10 cm (the pairs that claude_there_and_back.py
picks out of a full scan). That is about a ninth of the listening places. Every window of 40 cm is its own file, so many processes can share one card and a stopped run goes on where it was. Simulated.
  AIM=0.9 EVEN=0.8,0.5 UNION=2 SEED=42 python sim/lab/claude_far_windows.py G502 front [window numbers, else all]
  windows: $WIN_DIR/<villa>_<side>/w<n>.npz    all done: results/neon/raw_hollow_<villa>_<side>_far20_pole_back10.npz
On the card: tools/colab/fast_scan.py starts the processes. Not on the owner's laptop."""
import os, sys, time, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
villa, side = sys.argv[1:3]; ONLY = [int(n) for n in sys.argv[3:]]; NOIN = os.environ.get("VTAG", ""); OUT = f"{os.environ.get('WIN_DIR', 'results/neon/windows')}/{villa}_{side}{NOIN}"; os.makedirs(OUT, exist_ok=True)
import atexit, shutil, tempfile
os.environ["SCENE_DIR"] = tempfile.mkdtemp(prefix="clew_house_"); atexit.register(shutil.rmtree, os.environ["SCENE_DIR"], True)      # the house of this process alone
import drjit as dr
def keep_pairs(tx, rx, wide, S=.1):
    P = [(p, q) for p in tx for q in rx if p[2] == q[2] and abs(p[0] - q[0]) <= wide + 1e-9]; mid = np.array([(p[0] + q[0]) / 2 for p, q in P]); gap = np.array([abs(p[0] - q[0]) for p, q in P]); z = np.array([p[2] for p, _ in P]); K = set()
    for h in np.unique(z):
        for m in np.arange(mid.min(), mid.max() + 1e-6, S):
            I = np.nonzero((z == h) & (np.abs(mid - m) < .013))[0]
            if len(I): K.add(P[I[np.argmax(gap[I])]])
    print(f"{len(K)} pairs of {len(P)} same-height pairs", flush=True); return K
MARKS = []
def save(f, **k): np.savez(f[:-4] + "_part.npz", **k); os.replace(f[:-4] + "_part.npz", f)
def window(n, run, K, t, r):
    f = f"{OUT}/w{n:02d}.npz"
    if ONLY and n not in ONLY: return None
    if not os.path.exists(f):
        t0 = time.time(); h, _ = run(); save(f, h=h, hh=K.H_HOLLOW, s=time.time() - t0, tx=t, rx=r, scale=K.ELEMENT_SCALE, paths=np.array(K.PATH_COUNT), marks=json.dumps(K.rim_marks())); dr.flush_malloc_cache()
        print(f"window {n}: {time.time() - t0:.0f} s", time.strftime("%H:%M:%S"), flush=True)
    q = dict(np.load(f))
    if "tx" not in q: q.update(tx=np.array(t), rx=np.array(r), scale=K.ELEMENT_SCALE); save(f, **q)   # a window saved by the first version
    assert np.allclose(q["tx"], t) and np.allclose(q["rx"], r), "the saved window has other places"
    if "marks" in q: MARKS.append(str(q["marks"])); assert len(set(MARKS)) == 1, "windows traced with different settings"; K.rim_marks = lambda: json.loads(MARKS[0])      # what was on when it was traced, not in the process that puts the windows together
    K.H_HOLLOW = q["hh"]; return q["h"]
sys.argv = [sys.argv[0], villa, side, "20", "far20_pole_back10" + NOIN]; src = open(os.path.join(HERE, "claude_far_card.py")).read(); a = "s = s.split('if __name__ == \"__main__\":')[0]"; assert src.count(a) == 1
more = '''put("        for a_x in np.arange(-0.5, end - 1.0, WIN):", "        KEEP = keep_pairs(tx, rx, K.PANEL_W)\\n        for a_x in np.arange(-0.5, end - 1.0, WIN):")
put("r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]", "r = [p for p in rx if any((q, p) in KEEP for q in t)]")
put("            if not t: continue", "            if not t or not r: continue")
put("            h_, _ = K.run_split(xml, objs, [(*p, 'p') for p in th], [(*p, 'p') for p in rh], 8, int(rays))".replace("'", '"'), "            h_ = window(n_win, lambda: K.run_split(xml, objs, [(*p, 'p') for p in th], [(*p, 'p') for p in rh], 8, int(rays)), K, t, r)\\n            if h_ is None: n_win += 1; continue")
put("                    if abs(q[0] - p[0]) <= K.PANEL_W:", "                    if (p, q) in KEEP:")
put('MAX_PATHS="8388608"', 'MAX_PATHS=os.environ.get("PATH_ROOM", "1500000")')   # these few places want 0.9 million paths at most; a full list is traced again with more room
put('out_dir = "/content/neon_out"', 'out_dir = "results/neon"')
put("    dt = time.time() - t0", "    dt = time.time() - t0\\n    if ONLY: print('test windows only, no scan file written'); return")
'''
env = dict(__name__="card", __file__=os.path.join(HERE, "claude_far_card.py"))
src = src.replace(a, more + a).replace('g = dict(__name__="far",', 'g = dict(__name__="far", keep_pairs=keep_pairs, window=window, ONLY=ONLY,'); env.update(keep_pairs=keep_pairs, window=window, ONLY=ONLY)
exec(compile(src, "claude_far_card_laptop", "exec"), env)
