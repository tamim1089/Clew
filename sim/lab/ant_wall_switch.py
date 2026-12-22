"""Test 6: Crane's frozen wall rule imported untouched, one switch at a time, plus five cheating controls. Simulated. Truth only scores.
Predictions and kill line: docs/debate/agents/ant/wall_switch.md. Run: ... ant_wall_switch.py <G502|G503|G504>"""
import sys, os, hashlib, inspect; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest().startswith("96e000a9690e75ec"), "Crane's frozen file changed"
import numpy as np, crane_factory as F
C = F.C; DELAY = dict(G502=.095, G503=.094, G504=.069)          # m, left over after what the focusing removes; calculated before the freeze
villa = sys.argv[1]; files = [f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
u, v, A0, walls = F.load(villa, files); whole = u > -1; W = [w for w in walls if w["axis"] == "y"]

def focus(fs):
    out = {}
    for s, f in zip(("west", "east"), fs): _, x, d, M, _ = F.ns["focus_side_fullband"](f, villa, s); out[s] = (x, d, M)
    return out

def join(M, shift=0., far_db=0., swap=False):
    A = []
    for s in ("west", "east"):
        x, d, m = M[s]; col = lambda p, g: np.interp(g, d, m[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); own = s if not swap else ("east" if s == "west" else "west")
        depth = 15. - v if own == "east" else v
        a = np.array([col(p, depth + shift) for p in u]) - wall[:, None]; A.append(a - far_db * (depth > 7.5)[None, :])
    return np.nan_to_num(np.fmax(*A), nan=-999.)

M = focus(files); A = join(M); assert np.allclose(A, A0), "my map differs from Crane's"
def run_length(n):
    src = inspect.getsource(C.on_at); assert src.count(">= 8") == 1; ns = dict(C.__dict__); exec(src.replace(">= 8", f">= {n}"), ns); return ns["on_at"]
def score(a, ws=walls, on_at=None):
    old = C.on_at; C.on_at = on_at or old
    try: return F.score(u, v, a, ws, F.LIMIT, whole)
    finally: C.on_at = old

base = score(A)
def line(name, r, kind=""): print(f"{villa} {name:30s} shown {r[0]:.2f} wrong {r[1]:.2f}, {r[2]:5.1f} m drawn" + (f" | change {r[0] - base[0]:+.2f} {r[1] - base[1]:+.2f}" if kind == "switch" else "") + (f" | control {'FAILS as it should' if r[0] <= .10 else 'SCORES OVER 0.10'}" if kind == "control" else ""), flush=True)
line("base", base)
line("run 0.4 m", score(A, on_at=run_length(4)), "switch"); line("run 1.2 m", score(A, on_at=run_length(12)), "switch")
line("far half -3 dB", score(join(M, far_db=3.)), "switch"); line(f"depth +{DELAY[villa] * 100:.1f} cm", score(join(M, shift=DELAY[villa])), "switch")

lo, hi = min(w["a"] for w in W), max(w["b"] for w in W); ends = u[0] + u[-1]
line("control mirrored front-back", score(A, [dict(w, a=ends - w["b"], b=ends - w["a"], doors=[(ends - q[1], ends - q[0]) for q in w["doors"]]) for w in walls]), "control")
line("control sides swapped", score(join(M, swap=True)), "control")
line("control walls moved 2.5 m", score(A, [dict(w, at=w["at"] + 2.5) for w in walls]), "control")

tmp = os.environ["TMPDIR_ANT"]; order = np.random.default_rng(7).permutation(401); sf = []
for s, f in zip(("west", "east"), files):
    q = dict(np.load(f)); q["H_hollow"] = q["H_hollow"][:, order]; p = f"{tmp}/shuf_{villa}_{s}.npz"; np.savez(p, **q); sf.append(p)
line("control tones shuffled", score(join(focus(sf))), "control")
for p in sf: os.remove(p)

# random lines: every drawn line of the base keeps its length, gets a random start along the walk and a random depth
on = C.on_at(A, F.LIMIT); lines = []
for j in range(on.shape[1]):
    k = np.flatnonzero(on[:, j])
    if len(k): lines += [len(g) for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1)]
rng = np.random.default_rng(11); res = []; real = C.on_at
for _ in range(200):
    o = np.zeros_like(on)
    for n in lines: i = rng.integers(0, len(u) - n + 1); o[i:i + n, rng.integers(0, len(v))] = True
    res.append(score(A, on_at=lambda a, T, o=o: o))
line("control random lines (mean 200)", tuple(np.mean(res, 0)), "control")
print(f"{villa} random lines: 95th percentile shown {np.percentile([r[0] for r in res], 95):.2f}")
