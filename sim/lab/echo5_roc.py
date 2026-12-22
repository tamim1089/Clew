"""How well can walls be told from the rest in one set of soft maps, for any limit? No rule is fitted. Simulated.
Every 1 m piece of every possible line gets the evidence of lines.py from its best side; pieces are drawn strongest first (none within 0.25 m of a stronger one). Printed: metres of true wall drawn when wrong metres reach 5, 20 and 40 % of all drawn.
Usage: VILLA=G501 HARD=1 python echo5_roc.py <name> <soft maps> [mask]"""
import os, sys, numpy as np
name, folder = sys.argv[1:3]; sys.argv = ["x", folder, "mask" if "mask" in sys.argv[3:] else "clean"] + [q for q in sys.argv[3:] if q != "mask"]
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import echo5_plan as Q
L, P, A = Q.L, Q.P, Q.A; DY, DX = L.DY, L.DX; rows = []; true = 0
for ax, pair in dict(x=("back",), y=("west", "east")).items():
    T = [(t, sp) for _, t, sp in P.truth(ax)]; E = [Q.side(s, ax)[0] for s in pair]; E = [e for e in E if e is not None]; e = np.maximum.reduce(E) if len(E) > 1 else E[0]; n = e.shape[0] // 10
    e = np.stack([sum(q[i * 10:(i + 1) * 10] for q in [x]) .sum(0) for x in [e] for i in range(n)]); e = np.maximum(e, np.maximum(np.roll(e, 1, 1), np.roll(e, -1, 1)))
    lab = np.zeros_like(e)
    for t, sp in T:
        for i in range(n):
            c = sum(max(0, min(i + 1, b) - max(i, a)) for a, b in sp); true += c; j = np.arange(e.shape[1]); near = np.abs((j + .5) * DY - t); lab[i, near < .3] = np.where(near[near < .3] < .125, np.maximum(lab[i, near < .3], c), np.where(lab[i, near < .3] > 0, lab[i, near < .3], -1 if c > .3 else 0))
    used = np.zeros_like(e, bool); order = np.argsort(-e, axis=None)
    for k in order:
        i, j = divmod(int(k), e.shape[1])
        if e[i, j] <= 0: break
        if used[i, j]: continue
        used[i, max(0, j - 5):j + 6] = True; rows.append((e[i, j], max(lab[i, j], 0), lab[i, j] == 0))
rows.sort(reverse=True); s = np.array(rows); good, bad = np.cumsum(s[:, 1]), np.cumsum(s[:, 2]); share = bad / np.maximum(good + bad, 1e-9)
print(os.environ["VILLA"], f"{name:6s}", f"true {true:.0f} m;", " ".join(f"{int(q * 100)} % wrong: {good[share <= q].max() if (share <= q).any() else 0:.1f} m" for q in (.05, .2, .4)), f"| best possible (all marks) {good[-1]:.1f} m", flush=True)
