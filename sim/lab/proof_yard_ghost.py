"""Two looks made after proof_break.py's results, so neither is a test. Simulated.
yard: G502 with the garden in. Predicted ghost = the neighbour house mirrored in the face: at distance w from the face the
map position is w - extra/2 (extra = through-wall path the focusing adds). Then the same rule with those two depths
blanked (+-0.3 m) on the side that hears them.
edge: house width believed 10 cm short. Where the new wrong lines sit, and whether asking for a real peak (higher than
both neighbours, never the end of the search window) removes them.
  python sim/lab/proof_yard_ghost.py yard | edge"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, proof_break as B

def line(name, u, gx, Aw, Ae, walls):
    lim, M = B.draw(u, gx, Aw, Ae); s, w, d, atd, noth = B.score(u, walls, M)
    print(f"{name}: limit {lim:.1f}, shown {s:.3f} wrong {w:.3f}, drawn {d:.1f} m ({noth:.1f} m where nothing is)", flush=True)
    return M

if sys.argv[1] == "yard":
    u, gx, Aw, Ae, walls = B.levels(B.focus("yard"), "G502", "none")
    import villa as V
    at = {w["name"]: w["at"] for w in V.WALLS + V.BEHIND}
    half = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1)
    gw, ge = -at["next_w"] - half, 15. - (at["next_e"] - 15. - half)
    print(f"neighbours {-at['next_w']:.2f} m west, {at['next_e'] - 15:.2f} m east; predicted lines at x = {gw - .15:.2f} and {ge + .15:.2f} m")
    M = line("garden in, as is     ", u, gx, Aw, Ae, walls)
    print("  lines found at x =", sorted({round(float(q), 2) for _, q in M}))
    Aw = np.where(np.abs(gx - gw) < .3, -999., Aw); Ae = np.where(np.abs(gx - ge) < .3, -999., Ae)
    M = line("two depths blanked   ", u, gx, Aw, Ae, walls)
    print("  lines found at x =", sorted({round(float(q), 2) for _, q in M}))
else:
    plain = B.draw
    def real_peak(u, gx, Aw, Ae):
        A = np.maximum(Aw, Ae); keep = np.zeros(A.shape, bool); keep[:, 1:-1] = (A[:, 1:-1] > A[:, :-2]) & (A[:, 1:-1] > A[:, 2:])
        lim, M = plain(u, gx, Aw, Ae); j = lambda q: (int(np.argmin(np.abs(gx - (q + .15)))), int(np.argmin(np.abs(gx - (q - .15)))))
        return lim, [(k, q) for k, q in M if keep[k, j(q)[0]] or keep[k, j(q)[1]]]
    for h in ("G501", "G505"):
        for width in (15.0, 14.9):
            B.WIDTH = width; u, gx, Aw, Ae, walls = B.levels(B.focus("house"), h, "noext")
            B.draw = plain; M = line(f"{h} width {width} as is    ", u, gx, Aw, Ae, walls)
            here = lambda k: [w["at"] for w in walls if w["a"] < u[k] < w["b"]]
            bad = [round(float(q), 1) for k, q in M if not any(abs(q - a) <= .3 for a in here(k))]
            v, c = np.unique(bad, return_counts=True); top = np.argsort(c)[::-1][:3]
            print("   most common wrong positions x (m): marks ->", {float(v[i]): int(c[i]) for i in top})
            B.draw = real_peak; line(f"{h} width {width} real peak", u, gx, Aw, Ae, walls); B.draw = plain
