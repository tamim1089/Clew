"""Wall drawing limit from the scan alone: rules R1 to R3 of docs/debate/agents/crane/limit.md. Truth is used only to score. Simulated. No arguments."""
import sys, inspect; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
from scipy.ndimage import maximum_filter1d
u, v, WL = C.u, C.v, C.WL
src = inspect.getsource(H.focus_side_fullband)
for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.75, 17.45, DG)"), ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")):
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(H.__dict__); exec(src, ns)
vx = np.arange(-.72, 17.42, .03); FRONT = (vx >= -.75) & (vx <= -.2); DEEP = (vx >= 15.1) & (vx <= 17.4); IN = {}; EXT = {}
for s in ("west", "east"):
    _, x, d, M, _ = ns["focus_side_fullband"](f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz", "G502", s)
    row = lambda q, grid: np.interp(grid, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
    own = np.array([row(q, 15. - v if s == "east" else v) for q in u]); mid = np.nanmedian(own)
    IN[s] = np.nan_to_num(own - mid, nan=-999.); EXT[s] = np.nan_to_num(np.array([row(q, vx) for q in u]) - mid, nan=-999.)
TT = np.arange(3, 60, .5)
ON = {s: [C.on_at(EXT[s], T) for T in TT] for s in IN}
A_both = np.fmax(IN["west"], IN["east"]); W, at, has, hd = C.truth(WL)

def piece(sides, m):
    A = A_both if len(sides) == 2 else IN[sides[0]]
    ins = [C.on_at(A, T) & m[:, None] for T in TT]
    deep = np.array([sum(ON[s][i][m][:, DEEP].sum() for s in sides) * .1 for i in range(len(TT))])
    null = np.array([sum(ON[s][i][m][:, DEEP | FRONT].sum() for s in sides) * .1 for i in range(len(TT))])
    width = (DEEP.sum() + FRONT.sum()) * .03
    drawn = np.array([o.sum() * .1 for o in ins])
    def score(i):
        h, d, w, _ = C.count(ins[i], WL, False); hit = 0
        for n in range(len(W)):
            hit += sum((np.abs(v[ins[i][k]] - at[n]) <= .2).any() for k in np.flatnonzero(has[n] & m))
        return hit * .1 / ((has & m[None]).sum() * .1), w / max(d, 1e-9), d
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); z = np.sort(A[pk & m[:, None]])
    k = np.arange(1, len(z)); c = np.cumsum(z); otsu = z[1 + np.argmax(k * (len(z) - k) * (c[:-1] / k - (c[-1] - c[:-1]) / (len(z) - k)) ** 2) - 1]
    r1 = next(i for i in range(len(TT)) if deep[i] == 0)
    ok = [i for i in range(len(TT)) if drawn[i] >= 1 and null[i] / width * 13.8 <= .2 * drawn[i]]
    r2 = ok[0] if ok else None
    r3 = int(np.argmin(np.abs(TT - otsu)))
    best = max((score(i)[0], i) for i in range(len(TT)) if score(i)[2] >= 1 and score(i)[1] <= .2)[1] if any(score(i)[2] >= 1 and score(i)[1] <= .2 for i in range(len(TT))) else None
    out = []
    for name, i in (("R1", r1), ("R2", r2), ("R3", r3), ("best with truth", best)):
        if i is None: out.append(f"{name}: none"); continue
        s, w, d = score(i); out.append(f"{name}: T {TT[i]:.1f} shown {s:.2f} wrong {w:.2f}" + (" PASS" if name[0] == "R" and s >= .6 and w <= .2 else ""))
    return " | ".join(out)

med = np.median(u); first, second, whole = u < med, u >= med, np.ones(len(u), bool); both = ("west", "east")
for name, sd, m in [("whole, both sides", both, whole), ("first half", both, first), ("second half", both, second), ("west alone", ("west",), whole), ("east alone", ("east",), whole),
                    ("west, first half", ("west",), first), ("west, second half", ("west",), second), ("east, first half", ("east",), first), ("east, second half", ("east",), second)]:
    print(f"{name:18s} {piece(sd, m)}", flush=True)
