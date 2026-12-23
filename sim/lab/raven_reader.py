"""SURE READER, frozen before the first score (no truth, no lengths). Per man: from his rule C map, every 2.0 m stretch at every depth (step 0.05 m, from 1.2 m, garden strip 0.25 m at g and 2g masked).
level = mean over its lanes; margin = level minus the best level of the same lanes more than 0.5 m away. Candidates with margin >= 3 dB and level >= the file's own limit, surest first; one line per depth (none within 0.3 m of a taken one).
A taken stretch grows lane by lane while the level at that depth stays at or above the limit. Lines are drawn 0.25 m nearer (offset fitted on G501 to G504 by raven_sure.py).
  slot.sh python sim/lab/raven_reader.py                         scores stored G501 to G504, two men (a look, simulated)
  slot.sh python sim/lab/raven_reader.py <npz> [<npz>] [--lim -19]   one house, new files, scored the same way"""
import sys, io, re, contextlib; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
import crane_over as O
R, F = O.R, O.F
WIN, STEP_D, FAR, MARGIN, ONE, OFFSET = 20, .05, .5, 3., .3, .25
def read(q, lim=None):
    lim = q["lim"] if lim is None else lim; v, A = q["v"], q["Az"]; n = len(q["u"])
    d = np.arange(1.2, q["deep"] - .6, STEP_D); at = q["deep"] - d if q["flip"] else d
    M = np.array([np.interp(at, v, np.maximum(c, -60.), left=-60., right=-60.) for c in A])      # lanes x depths
    g = q["gap"]; ok = (np.abs(d - g) > .25) & (np.abs(d - 2 * g) > .25); M[:, ~ok] = -60.
    cs = np.vstack([np.zeros(len(d)), np.cumsum(M, 0)]); L = (cs[WIN:] - cs[:-WIN]) / WIN         # windows x depths
    far = np.abs(d[:, None] - d[None, :]) > FAR; other = np.where(far[None], L[:, None, :], -np.inf).max(2); mg = L - other
    taken, out = [], []
    for i, j in sorted(zip(*np.nonzero((mg >= MARGIN) & (L >= lim))), key=lambda t: -mg[t]):
        if any(abs(d[j] - x) <= ONE for x in taken): continue
        a, b = i, i + WIN
        while a > 0 and M[a - 1, j] >= lim: a -= 1
        while b < n and M[b, j] >= lim: b += 1
        taken.append(d[j]); dd = d[j] - OFFSET
        out += [(k, float(q["deep"] - dd if q["flip"] else dd)) for k in range(a, b)]
    return out if q["heard"] else []
def show(name, sides):
    a, m = O.union(sides), O.union(sides, shift=1.); g, u = O.union(sides, ("ground",)), O.union(sides, ("up",))
    print(f"{name}: shown {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m, wrong {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m, moved 1 m {m[0] / max(m[1], 1):.2f} | ground {g[0] / max(g[1], 1):.2f}, up {u[0] / max(u[1], 1):.2f}", flush=True)
    return a, m
files = [x for x in sys.argv[1:] if x.endswith(".npz")]; lim = float(sys.argv[sys.argv.index("--lim") + 1]) if "--lim" in sys.argv else None
if files:
    with contextlib.redirect_stdout(io.StringIO()):
        S = []
        for f in files: q = R.load(f); q["heard"] = F.V.heard(f)[0]; S.append((q, read(q, lim)))
    show("+".join(re.search(r"raw_hollow_(\w+?_\w+?)_far20", f).group(1) for f in files), S)
else:
    T = np.zeros(6); npass = 0
    for h in ("G501", "G502", "G503", "G504"):
        with contextlib.redirect_stdout(io.StringIO()):
            S = []
            for s in ("front", "back"): q = O.load(h, s); S.append((q, read(q, lim)))
        a, m = show(h, S); T += [a[0], a[1], a[2], a[3], m[0], m[1]]; npass += a[0] / a[1] >= .3 and a[2] / max(a[3], 1) <= .3 and m[0] / max(m[1], 1) < .05
    print(f"all four: shown {T[0] / T[1]:.3f}, wrong {T[2] / max(T[3], 1):.3f}, moved {T[4] / T[5]:.3f}; {npass} of 4 pass (rule C today: 0.356/0.377/0.027, 1 of 4)")
