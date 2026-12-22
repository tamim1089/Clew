"""My 0.49 (side average removed, both sides agree, real yard, G502) again with the two walls that sit on garden-copy depths taken out of the count,
with plain lines at the copy depths as control. Also where the copies fall in G503 and G504. Simulated. No arguments."""
import os, sys
os.environ["PAIRS"] = "west"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, raven_lowrank as RL, importlib
src = open("sim/lab/claude_p1_score4.py").read(); src = src[src.index("def score(get, kind):"):src.index('if __name__ == "__main__":')]
src = src.replace("np.fmax(*B)", "np.fmin(*B)")
# walls in OUT_ are neither scored nor counted: no hits, no metres in the total, and marks on them are dropped
src = src.replace("tot += has.sum() * .1", "gone = np.array([w['name'] in OUT_ for w in W]); skip = (has & gone[:, None]).copy(); has = has & ~gone[:, None]; hd = hd & ~gone[:, None]; tot += has.sum() * .1")
src = src.replace("i, j = np.nonzero(on & keep)", "i, j = np.nonzero(on & keep); q_ = ~(skip[:, i].T & (np.abs(at[None] - v[j][:, None]) <= .3)).any(1); i, j = i[q_], j[q_]")
a = src.index("    k = np.argmin("); src = src[:a] + """    h, d, w, _ = C[0.].T
    for wl in (.5, .2, .1):
        ok = (w <= wl * np.maximum(d, 1e-9)) & (d >= 1); t = np.flatnonzero(ok)[np.argmax(h[ok])] if ok.any() else None
        if t is None: print(f'  at {wl:.2f} wrong: nothing', flush=True); continue
        print(f'  radar at {wl:.2f} wrong: shown {h[t] / tot:.2f} of {tot:.1f} m, {d[t]:.1f} m drawn', flush=True); LINES(W, has, skip, at, u, v, d[t])
"""
def LINES(W, has, skip, at, u, v, metres):
    for name, depths in (("13.21 and 8.77", (13.21, 8.77)),):
        cells = [(i, int(np.argmin(np.abs(v - dp)))) for dp in depths for i in range(len(u))]
        cells = [(i, j) for i, j in cells if not (skip[:, i] & (np.abs(at - v[j]) <= .3)).any()]
        full = len(cells) * .1; take = [cells[k] for k in np.unique(np.linspace(0, len(cells) - 1, min(len(cells), int(round(metres * 10)))).astype(int))]
        hit = sum(any(i == k and abs(v[j] - at[n]) <= .2 for i, j in take) for n in range(len(W)) for k in np.flatnonzero(has[n]))
        wr = np.mean([not (has[:, i] & (np.abs(at - v[j]) <= .3)).any() for i, j in take])
        print(f"    control, {len(take) * .1:.1f} m of plain lines at {name} m (no radar): shown {hit / has.sum():.2f} wrong {wr:.2f}")
for tag, gone in (("all walls", ()), ("g_y_step and g_y_street0 taken out", ("g_y_step", "g_y_street0"))):
    ns = dict(S4.__dict__); ns.update(OUT_=gone, LINES=LINES); exec(src, ns); print(tag); ns["score"](RL.get, "mean:none")

for h in ("G502", "G503", "G504"):
    os.environ.update(HARD="1", VILLA=h, SIDE="west"); import villa as V; importlib.reload(V)
    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1); g = V.OUT["gap"]; n = V.OUT["neighbours"]
    cop = []
    for s in ("west", "east"):
        nb = (n.get(s) or {}).get("d"); ms = [("garden wall", g[s])] + ([("neighbour", nb), ("garden + neighbour", g[s] + nb)] if nb else [])
        cop += [(s, k, (m - dO) if s == "west" else 15 - (m - dO), m if s == "west" else 15 - m) for k, m in ms]
    print(f"{h}: copy depths from west, m:", ", ".join(f"{s} {k} {c:.2f}" for s, k, c, r in cop))
    for w in [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]:
        near_ = [f"{s} {k} {c:.2f}" for s, k, c, r in cop if min(abs(c - w["at"]), abs(r - w["at"])) <= .3]
        print(f"  {w['name']:12s} at {w['at']:5.2f} m, {w['b'] - w['a']:.1f} m long:", "; ".join(near_) if near_ else "clear")
