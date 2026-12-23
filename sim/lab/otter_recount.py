"""Otter: old scorer against strict (lines joined at the middle without truth; one line explains one wall). Seen houses only. SIMULATED, stored scans.  slot.sh python sim/lab/otter_recount.py [one]"""
import sys, io, contextlib, pickle, time; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_honest_lines as C
O = C.O; H = ("G501", "G502", "G503", "G504"); t0 = time.time()
Q = pickle.load(open("/tmp/claude-1000/s/314614984985/scratchpad/otter_q.pkl", "rb"))
L = {h: [(q, O.lines(q)) for q in Q[h]] for h in H}
def r(a): return a[0] / a[1], a[2] / max(a[3], 1)
def row(name, sides_by_house, floors=("ground", "up")):
    T = np.zeros((2, 4)); n = [0, 0]; out = []
    for h, S in sides_by_house.items():
        v = []
        for i, f in enumerate((lambda s, k: O.union(s, shift=k), lambda s, k: C.honest(s, k))):
            a, m = f(S, 0.), f(S, 1.); T[i] += a; s, w = r(a); n[i] += s >= .3 and w <= .3 and r(m)[0] < .05; v.append(f"{s:.2f}/{w:.2f}")
        out.append(f"{h} {v[0]} -> {v[1]}")
    print(f"{name}: " + "; ".join(out) + f" | all {r(T[0])[0]:.3f}/{r(T[0])[1]:.3f} {n[0]} of {len(out)} -> {r(T[1])[0]:.3f}/{r(T[1])[1]:.3f} {n[1]} of {len(out)}", flush=True)
row("two men rule C", L)
row("street man alone", {h: L[h][:1] for h in H}); row("back man alone", {h: L[h][1:] for h in H})
E = {"G501": 0., "G502": -.03, "G503": .26, "G504": 0.}
row("two men, front-back depth shift", {h: [(q, [(k, p - E[h] if i == 0 else p + E[h]) for k, p in M]) for i, (q, M) in enumerate(L[h])] for h in H})
# one man: how often one line explains two wall places, and two lines one
two = dbl = lines = 0
for h in H:
    for q, M in L[h]:
        T = O.R.places(dict(q, W=O.walls(q, O.G)))
        for k, p in M:
            seen = [z for z in T[k] if not O.strip(q, z)]; lines += 1; two += sum(abs(p - z) <= .2 for z in seen) > 1
        for k, w in enumerate(T):
            for z in w:
                if not O.strip(q, z): dbl += max(sum(j == k and abs(p - z) <= .3 for j, p in M) - 1, 0)
print(f"one man, 8 files: {lines} lines; {two} explain two wall places; {dbl} are a second line on the same wall")
import crane_floors as F
for h, s, z in (("G503", "front", 4.1), ("G503", "front", 5.9)):
    f = f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_z41_59.npz"
    with contextlib.redirect_stdout(io.StringIO()):
        q = F.load(F.row_files(f, h, s)[z]); qf = dict(q, W=O.walls(q, ("up",))); M = F.lines(q)
    a = O.union([(qf, M)], ("up",)); b = C.honest([(qf, M)]); print(f"{h} {s} {z} m alone, upstairs: old {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m / {a[2] / max(a[3], 1):.2f} of {a[3] * .1:.1f} m -> strict {b[0] / b[1]:.2f} of {b[1] * .1:.1f} m / {b[2] / max(b[3], 1):.2f} of {b[3] * .1:.1f} m")
print(f"{time.time() - t0:.0f} s")
