"""A wall counts only when west and east give two marks one wall thickness apart, in a set order. G502, 1.0 m, real yard, side average removed.
Declared in docs/debate/agents/otter/real_yard.md. Truth scores and picks the limit (best case). Simulated. Run: ... otter_pairs.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, otter_farwall as O
C, u, v, WL = O.C, O.u, O.v, O.WL; TT = np.arange(3, 60, .5)
A = {s: np.nan_to_num(O.maps(O.F % (s, "none"), s, True)[0], nan=-999.) for s in ("west", "east")}
ON = [{s: C.on_at(A[s], T) for s in A} for T in TT]

def pairs(i, lo, hi):
    """marks at the middle of (west, east) with v_east - v_west in [lo, hi]."""
    out = np.zeros((len(u), len(v)), bool)
    for k in range(len(u)):
        w, e = np.flatnonzero(ON[i]["west"][k]), np.flatnonzero(ON[i]["east"][k])
        if len(w) and len(e):
            d = v[e][None] - v[w][:, None]; a, b = np.nonzero((d >= lo - 1e-6) & (d <= hi + 1e-6)); out[k, (w[a] + e[b]) // 2] = True
    return out

def score(on, shift=0.):
    W2 = [dict(w, at=w["at"] + shift) for w in WL]; W, at, has, hd = C.truth(W2)
    _, dr, wr, _ = C.count(on, W2); _, _, wf, _ = C.count(on, W2, True)
    hit = {W[n]["name"]: sum((np.abs(v[on[k]] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])) * .1 for n in range(len(W))}
    return sum(hit.values()) / (has.sum() * .1), wr / max(dr, 1e-9), dr, wf / max(dr, 1e-9), hit

def best(lo, hi, shift=0.):
    ok = [(s[0], -i, i) for i in range(len(TT)) for s in [score(pairs(i, lo, hi), shift)] if s[2] >= 1 and s[1] <= .2]
    return max(ok)[2] if ok else None

def line(name, i, lo, hi, shift=0.):
    if i is None: print(f"{name:34s} no limit reaches 0.20 wrong with 1 m drawn: 0.00 shown"); return
    on = pairs(i, lo, hi); s, w, dr, wf, hit = score(on, shift)
    print(f"{name:34s} T {TT[i]:4.1f} shown {s:.2f} wrong {w:.2f} ({wf:.2f} doorways forgiven), {dr:.1f} m drawn | " + ", ".join(f"{n} {m:.1f}" for n, m in hit.items()))

CASES = [("right order (west first)", .10, .30, 0.), ("wrong order (east first)", -.30, -.10, 0.), ("thick 0.5-0.7, west first", .50, .70, 0.),
         ("thick 0.5-0.7, east first", -.70, -.50, 0.), ("right order, walls +1.0", .10, .30, 1.0), ("right order, walls -1.0", .10, .30, -1.0),
         ("east first, walls +1.0", -.30, -.10, 1.0), ("east first, walls -1.0", -.30, -.10, -1.0)]
i0 = best(.10, .30)
print("-- each at its own best limit"); [line(n, best(lo, hi, m), lo, hi, m) for n, lo, hi, m in CASES]
print("-- all at the right order's best limit" + ("" if i0 is not None else " (none exists)"))
if i0 is not None: [line(n, i0, lo, hi, m) for n, lo, hi, m in CASES]
j = best(-.30, -.10)
if j is not None:
    print("-- all at the east-first best limit"); [line(n, j, lo, hi, m) for n, lo, hi, m in CASES]
    on = pairs(j, -.30, -.10); med = np.median(u)
    for part, sel in (("first half", u < med), ("second half", u >= med)):
        W, at, has, hd = C.truth(WL); o = on & sel[:, None]; _, dr, wr, _ = C.count(o, WL)
        hit = sum((np.abs(v[o[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n] & sel)); print(f"east first, {part}: shown {hit / (has & sel[None]).sum():.2f} wrong {wr / max(dr, 1e-9):.2f}")
