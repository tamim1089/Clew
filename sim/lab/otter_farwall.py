"""Crane's far-wall limit (crane_farwall.py arithmetic, unchanged) on other input maps: side average removed per antenna pair type, real yard,
east and west joined by the SMALLER excess. Also west low rows. Truth only scores. Simulated. Run: ... otter_farwall.py real | low | walls"""
import os, sys, inspect, tempfile; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H, things_physics as P
u, v, WL = C.u, C.v, C.WL; db = lambda x: 10 * np.log10(np.mean(np.abs(x) ** 2)); K = -2 * db(P.T_IN) + db(P.R_IN) - db(P.R_OUT)
src = inspect.getsource(H.focus_side_fullband)
for a, b in (("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.75, 17.45, DG)"), ("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")):
    assert src.count(a) == 1; src = src.replace(a, b)
ns = dict(H.__dict__); exec(src, ns); vx = np.arange(-.72, 17.42, .03); FAR = (vx >= 14.5) & (vx <= 15.4); T = tempfile.mkdtemp()
F = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; LOW = "results/neon/raw_hollow_G502_west_low_v1_base.npz"

def maps(f, s, mean):
    """depth maps on v (walls) and vx (far wall), both minus the side middle."""
    a = np.load(f); d = {n: a[n] for n in a.files}
    if mean:
        h = d["H_hollow"].astype(complex); tx, rx = d["tx"], d["rx"]; key = np.round(np.c_[rx - tx, tx[:, 1:], rx[:, 1:]], 2); g = np.unique(key, axis=0, return_inverse=True)[1].ravel()
        for q in np.unique(g): h[g == q] -= h[g == q].mean(0)
        d["H_hollow"] = h
    p = f"{T}/raw.npz"; np.savez(p, **d); _, x, dd, M, _ = ns["focus_side_fullband"](p, "G502", s); os.remove(p)
    row = lambda q, grid: np.interp(grid, dd, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
    own = np.array([row(q, 15. - v if s == "east" else v) for q in u]); mid = np.nanmedian(own)
    return own - mid, np.array([row(q, vx) for q in u]) - mid

def excess(wallmap, farmap):
    far = farmap[:, FAR]; far = np.where(np.isfinite(far), far, -999.).max(1); lim = np.where(far > -900, far + K, np.nan)
    return np.where(np.isfinite(lim)[:, None] & np.isfinite(wallmap), wallmap - lim[:, None], -999.), lim

def report(name, E, shifts=(0., 1.0, -1.0, 2.5, -2.5)):
    on = C.on_at(E, 0.); med = np.median(u); print(name)
    for m in shifts:
        W2 = [dict(w, at=w["at"] + m) for w in WL]; W, at, has, hd = C.truth(W2)
        for part, sel in (("whole", u > -1), ("first half", u < med), ("second half", u >= med)):
            if m and part != "whole": continue
            o = on & sel[:, None]; out = []
            for forgive in (False, True):
                _, dr, wr, _ = C.count(o, W2, forgive); hit = sum((np.abs(v[o[k]] - at[n]) <= .2).any() for n in range(len(W)) for k in np.flatnonzero(has[n] & sel))
                out.append((hit / (has & sel[None]).sum(), wr / max(dr, 1e-9), dr))
            (s, w, dr), (_, wf, _) = out
            print(f"  {'walls moved %+.1f m' % m if m else part:18s} shown {s:.2f} wrong {w:.2f} ({wf:.2f} doorways forgiven), {dr:.1f} m drawn" + ("" if m else (" PASS" if s >= .6 and w <= .2 else " FAIL")))

if __name__ == "__main__":
    what = sys.argv[1]
    if what in ("real", "walls"):
        M = {s: (maps(F % (s, "none"), s, True), maps(F % (s, "none"), s, False)) for s in ("west", "east")}
        A = {s: excess(M[s][0][0], M[s][0][1]) for s in M}; B = {s: excess(M[s][0][0], M[s][1][1]) for s in M}
        for tag, X in (("A: far wall from the filtered map", A), ("B: far wall from the unfiltered map", B)):
            for s in X: print(f"{tag[0]} {s}: limit median {np.nanmedian(X[s][1]):.1f} dB over side middle, {np.isfinite(X[s][1]).sum()} of {len(u)} columns")
        if what == "real":
            for tag, X in (("A: far wall from the filtered map", A), ("B: far wall from the unfiltered map", B)):
                report(tag + ", east AND west", np.fmin(X["west"][0], X["east"][0]))
                for s in X: report(f"{tag[0]}: {s} alone", X[s][0], (0.,))
    if what == "low":
        for mean in (True, False):
            tag = "side average removed" if mean else "no filter"
            lm = maps(LOW, "west", mean); wm = maps(F % ("west", "noext"), "west", mean); em = maps(F % ("east", "noext"), "east", mean)
            lo, hi, ea = (excess(*z)[0] for z in (lm, wm, em))
            report(f"{tag}, west LOW rows alone (no yard)", lo, (0.,)); report(f"{tag}, west 2.0+2.3 m rows alone (no yard)", hi, (0.,))
            report(f"{tag}, west low AND east 2.3 (no yard)", np.fmin(lo, ea), (0., 2.5)); report(f"{tag}, west 2.3 AND east 2.3 (no yard)", np.fmin(hi, ea), (0.,))
    if what == "walls":
        W, at, has, hd = C.truth(WL); seen = lambda on: np.array([[bool(has[n, k]) and bool((np.abs(v[on[k]] - at[n]) <= .2).any()) for k in range(len(u))] for n in range(len(W))])
        chk = {s: excess(*maps(F % (s, "noext"), s, False))[0] for s in ("west", "east")}
        report("CHECK, Crane's own case (no filter, yard removed, stronger side); should read 0.76 / 0.19", np.fmax(chk["west"], chk["east"]), (0.,))
        report("same, east AND west", np.fmin(chk["west"], chk["east"]), (0.,))
        for tag, src_, mean in (("Crane's case: no filter, yard removed", "noext", False), ("my map: side average removed, real yard", "none", True)):
            S = {}
            for s in ("west", "east"):
                wm = maps(F % (s, src_), s, mean)[0]; A = np.nan_to_num(wm, nan=-999.); b = C.best(A, WL); S[s] = seen(C.on_at(A, b[1])) if b[1] is not None else np.zeros_like(has)
                print(f"{tag}, {s}: own limit picked with truth shows {b[0]:.2f} at 0.20 wrong")
            w_, e_ = S["west"], S["east"]
            for n in range(len(W)):
                m = lambda q: q[n].sum() * .1
                print(f"  {W[n]['name']:12s} {m(has):4.1f} m long, {at[n]:5.2f} m from west / {15 - at[n]:5.2f} from east: both {m(w_ & e_):.1f}, west only {m(w_ & ~e_):.1f}, east only {m(e_ & ~w_):.1f}, neither {m(has & ~w_ & ~e_):.1f} m")
