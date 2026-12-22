"""Where do the echoes sit? For each face: level by depth over the stretch of each FIRST wall (nothing in front from that face),
then the same after shifting the walls in depth or mirroring the house along the face, to catch a misplaced scan.
Simulated. Truth is used only to look. Run: proof_g503_look.py G502 G503"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C

for house in sys.argv[1:]:
    V_depth = None
    for side in ("west", "east"):
        f = f"results/neon/raw_hollow_{house}_{side}_d100_noext_fb40.npz"
        V, x, d, M, _ = F.ns["focus_side_fullband"](f, house, side)
        walls = [w for w in C.plan(house) if w["axis"] == "y"]
        depth = lambda w: w["at"] if side == "west" else 15. - w["at"]
        ref = {i: np.nanmax(np.interp(np.arange(-.15, .25, .03), d, M[i], left=np.nan, right=np.nan)) for i in range(len(x)) if np.isfinite(M[i]).any()}
        L = {i: M[i] - ref[i] for i in ref}
        covers = lambda w, p: w["a"] < p < w["b"] and not any(a <= p <= b for a, b in w["doors"])
        first = []
        for w in walls:
            cols = [i for i in L if covers(w, x[i]) and not any(covers(o, x[i]) and depth(o) < depth(w) - .3 for o in walls)]
            if cols: first.append((w, cols))
        keep = (d > .6) & (d < 14.4)
        floor = np.nanmedian(np.array([L[i][keep] for i in L]))
        print(f"{house} {side}: median level over all depths {floor:.1f} dB under the outer wall")
        for w, cols in first:
            prof = np.nanmedian(np.array([L[i] for i in cols]), 0)
            j = np.flatnonzero(np.abs(d - depth(w)) <= .2); k = j[np.nanargmax(prof[j])]
            top = prof[k] >= np.nanmax(prof[(np.abs(d - d[k]) <= .4)]) - 1e-9
            beside = np.nanmedian(prof[(np.abs(d - depth(w)) > .4) & (np.abs(d - depth(w)) < 1.2)])
            print(f"   first wall at depth {depth(w):5.2f} m, {len(cols)*.1:4.1f} m long: {prof[k]:6.1f} dB there, {beside:6.1f} dB beside it, peak {'yes' if top else 'no'}")
        for mirror in (False, True):
            got = []
            for off in np.arange(-1.5, 1.51, .1):
                vals = []
                for w, cols in first:
                    for i in cols:
                        ii = i if not mirror else int(np.argmin(np.abs(x - (V.OUT["depth"] - x[i]))))
                        if ii in L and np.isfinite(L[ii]).any():
                            vals.append(np.interp(depth(w) + off, d, L[ii]))
                got.append((float(np.nanmedian(vals)), round(float(off), 1)))
            best = max(got)
            at0 = [g for g in got if abs(g[1]) < 1e-9][0][0]
            print(f"   walls {'mirrored along the face' if mirror else 'as planned'}: median level at them {at0:.1f} dB, best shift {best[1]:+.1f} m gives {best[0]:.1f} dB")

    # second pass: where exactly is each first wall's peak, and where is the outer wall's
    for side in ("west", "east"):
        f = f"results/neon/raw_hollow_{house}_{side}_d100_noext_fb40.npz"
        V, x, d, M, _ = F.ns["focus_side_fullband"](f, house, side)
        good = [i for i in range(len(x)) if np.isfinite(M[i]).any()]
        near0 = np.flatnonzero((d > -.21) & (d < 1.0))
        outer = [float(d[near0][np.nanargmax(M[i][near0])]) for i in good]
        walls = [w for w in C.plan(house) if w["axis"] == "y"]
        depth = lambda w: w["at"] if side == "west" else 15. - w["at"]
        covers = lambda w, p: w["a"] < p < w["b"] and not any(a <= p <= b for a, b in w["doors"])
        off, lev = [], []
        for w in walls:
            for i in good:
                if covers(w, x[i]) and not any(covers(o, x[i]) and depth(o) < depth(w) - .3 for o in walls):
                    j = np.flatnonzero(np.abs(d - depth(w)) <= .8); k = j[np.nanargmax(M[i][j])]
                    ref = np.nanmax(np.interp(np.arange(-.15, .25, .03), d, M[i]))
                    off.append(float(d[k] - depth(w))); lev.append(float(M[i][k] - ref))
        q = lambda v: " ".join(f"{p:+.2f}" for p in np.percentile(v, (10, 50, 90)))
        print(f"{house} {side}: outer wall peak at {np.median(outer):+.2f} m | first wall peak minus plan depth, 10/50/90 %: {q(off)} m | level 10/50/90 %: "
              + " ".join(f"{p:.0f}" for p in np.percentile(lev, (10, 50, 90))) + f" dB | outer {V.EXT_T} m, eps {V.HB_EPS * V.EPSF.get('out', 1.0):.2f}, inner walls t {sorted({w['t'] for w in walls})} eps factor in {V.EPSF.get('in', 1.0):.2f}")
