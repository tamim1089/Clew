"""Controls behind the "20 m:" rows in crane/items.md, on G502 west and front pole from 20 m. Rule C's lines and B's maps, nothing set here. Practice house, simulated. No arguments."""
import os, sys, glob; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_far_c as R, crane_controls as C
rng = np.random.default_rng(1)
def both(q, W): p = dict(q, W=W); return p
def tmp(f, tag, keep_pairs=None, tones=None):
    d = dict(np.load(f)); 
    if keep_pairs is not None:
        k = keep_pairs(d["tx"], d["rx"]); d.update(H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k])
    if tones is not None: d.update(H_hollow=d["H_hollow"][:, tones], freqs=d["freqs"][tones])
    p = f"/tmp/claude-1000/s/314614984985/scratchpad/{tag}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, **d); return p
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"; q = R.load(f); M = R.lines(q, "C"); s, w, t, d = R.score(q, M)
    print(f"== {side}: C shown {s:.2f} wrong {w:.2f}; garden {q['gap']:.2f} m")
    for h in ("G503", "G504", "G505"):
        W = S.walls_of(h, side) + S.walls_of(h, side, True); print(f"  same lines against the walls of {h}: shown {R.score(dict(q, W=W), M)[0]:.2f} wrong {R.score(dict(q, W=W), M)[1]:.2f}")
    S.walls_of("G502", side)
    sh = [R.score(q, [(k2, p) for (k, p), k2 in zip(M, rng.permutation(len(q["u"]))[[k for k, _ in M]])])[:2] for _ in range(20)]
    print(f"  places along the walk shuffled (20 times): shown {np.mean([a for a, _ in sh]):.2f} wrong {np.mean([b for _, b in sh]):.2f}")
    g = q["gap"]; full = [(k, z) for k in range(len(q["u"])) for z in ((q["deep"] - g, q["deep"] - 2 * g) if q["flip"] else (g, 2 * g))]
    print(f"  full lines at the ping-pong depths {q['gap']:.2f} and {2 * q['gap']:.2f} m: shown {R.score(q, full)[0]:.2f}")
    deep = S.walls_of("G502", side) and q["deep"]
    for tag, kp, tn in (("lowhalf", None, slice(0, 201)), ("highhalf", None, slice(200, 401)), ("row23", lambda a, b: (np.round(a[:, 2], 1) == 2.3) & (np.round(b[:, 2], 1) == 2.3), None), ("row28", lambda a, b: (np.round(a[:, 2], 1) == 2.8) & (np.round(b[:, 2], 1) == 2.8), None)):
        p = tmp(f, tag, kp, tn); o = R.load(p); N = R.lines(o, "C"); a = R.score(o, N); print(f"  {tag}: shown {a[0]:.2f} wrong {a[1]:.2f}, {a[3]:.1f} m drawn"); os.remove(p)
        for x in glob.glob(f"/tmp/claude-1000/s/314614984985/scratchpad/late_{os.path.basename(f)}"): os.remove(x)
    import villa as V
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); print(f"  walk blinded by outer doors: {sum(b - a + .6 for a, b in o['doors']):.1f} m; spreading to 3, 7.5, 11.4 m deep from {float(np.load(f)['dist']):.1f} m:", [round(float(20 * np.log10((np.load(f)['dist'] + z) / np.load(f)['dist'])), 1) for z in (3, 7.5, 11.4)])
