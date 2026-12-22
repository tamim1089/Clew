"""Factory drawing limit (docs/debate/agents/crane/factory_limit.md). Simulated. Truth only scores (and sets the limit once, on G502).
Run: ... crane_factory.py set                                  finds the limit on G502
     ... crane_factory.py <G5xx> <west.npz> <east.npz>         scores a house with the frozen limit and at 3 and 6 dB off"""
import sys, os, inspect, importlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, neon_hood_reconstruct as H, crane_controls as C
from scipy.ndimage import maximum_filter1d
LIMIT = -32.5  # dB against the outer wall's echo at the same spot; set on G502 2026-12-22 20:50, frozen
src = inspect.getsource(H.focus_side_fullband)
for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.21, L_depth - 0.55, DG)"), ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")):
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(H.__dict__); exec(src, ns)

def load(villa, files):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V; importlib.reload(V)
    u = np.arange(.5, V.OUT["depth"] - .5, .1); v = np.arange(.6, 15. - .6, .03); A = []
    for s, f in zip(("west", "east"), files):
        q = np.load(f); assert float(q["dist"]) == 1.0 and sorted({round(float(z), 2) for z in q["tx"][:, 2]}) == [2.0, 2.3], f"{f}: needs 1.0 m and rows 2.0 and 2.3"
        _, x, d, M, _ = ns["focus_side_fullband"](f, villa, s)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        A.append(np.array([col(p, 15. - v if s == "east" else v) for p in u]) - wall[:, None])
    return u, v, np.nan_to_num(np.fmax(*A), nan=-999.), C.plan(villa)

def score(u, v, A, walls, T, m):
    on = C.on_at(A, T) & m[:, None]; W = [w for w in walls if w["axis"] == "y"]; at = np.array([w["at"] for w in W]); near = C.near
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W]); i, j = np.nonzero(on)
    tot = (has & m[None]).sum()
    if not len(i): return 0., 0., 0.
    wrong = (np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1) > .3).mean()
    hit = sum((np.abs(v[on[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n] & m))
    return hit / tot, wrong, len(i) * .1

if __name__ == "__main__":
    if sys.argv[1] == "set":
        villa, files = "G502", [f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
    else:
        villa, files = sys.argv[1], sys.argv[2:4]; assert LIMIT is not None
    u, v, A, walls = load(villa, files); whole = u > -1
    if sys.argv[1] == "set":
        for T in np.arange(-80, 0, .5):
            s, w, d = score(u, v, A, walls, T, whole)
            if d >= 1 and w <= .2: print(f"limit {T} dB: shown {s:.2f}, wrong {w:.2f}, {d:.1f} m drawn"); break
    else:
        med = np.median(u)
        for off in (-6, -3, 0, 3, 6):
            r = [score(u, v, A, walls, LIMIT + off, m) for m in (whole, u < med, u >= med)]
            print(f"limit {LIMIT + off:.1f} ({off:+d} dB): " + " | ".join(f"{n} shown {s:.2f} wrong {w:.2f}" for n, (s, w, d) in zip(("whole", "first half", "second half"), r)) + f" | {r[0][2]:.1f} m drawn")
        s, w, d = score(u, v, A, walls, LIMIT, whole)
        if villa != "G502": print("VERDICT:", "DEAD" if w > .3 or s < .5 else "holds", f"(shown {s:.2f}, wrong {w:.2f}; kill: wrong over 0.30 or shown under 0.50)")
