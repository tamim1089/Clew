"""Second baseline for the excess number: the same drawing slid in depth (wrapped round), every slide of 0.5 m or more. It keeps the spacing of the lines. G502 base and shuffled tones only. Simulated.
Guess before the run: shuffled tones excess near 0.00, base still about +0.6."""
import os, sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]; import crane_factory as F
files = [f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz" for s in ("west", "east")]; u, v, A, walls = F.load("G502", files); C = F.C; keep = C.on_at; tmp = os.environ["TMPDIR_ANT"]; order = np.random.default_rng(7).permutation(401); sf = []
for s, f in zip(("west", "east"), files):
    q = dict(np.load(f)); q["H_hollow"] = q["H_hollow"][:, order]; p = f"{tmp}/shuf_{s}.npz"; np.savez(p, **q); sf.append(p)
for name, a in (("base", A), ("tones shuffled", F.load("G502", sf)[2])):
    on = keep(a, F.LIMIT); r = F.score(u, v, a, walls, F.LIMIT, u > -1); got = []
    for k in range(17, len(v) - 16):
        o = np.roll(on, k, axis=1); C.on_at = lambda x, t, o=o: o; got.append(F.score(u, v, a, walls, F.LIMIT, u > -1)[0]); C.on_at = keep
    print(f"G502 {name:15s}: shown {r[0]:.2f}, same drawing slid in depth {np.mean(got):.2f} ({len(got)} slides), excess {r[0] - np.mean(got):+.2f}, {r[2]:.1f} m")
for p in sf: os.remove(p)
