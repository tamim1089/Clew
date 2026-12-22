"""Upstairs G502 with the yard taken out, as the 'no_ext_bound' traces do (neighbour, rear walls, street, car removed;
house, front garden wall and ground kept). CALCULATED with the image model (specular only). Scored by the team rule at
20 % wrong with the limit picked from the true plan, and by Crane's frozen limit (-32.5 dB against the outer wall's echo
at the same spot; marking rule copied from sim/lab/crane_controls.on_at).
Usage: python upstairs_noyard.py run <west|east> <z1> <z2> <part 0|1>   |   python upstairs_noyard.py score"""
import os, sys, time
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import numpy as np, villa as V
from scipy.ndimage import maximum_filter1d

OUTDIR = os.path.join(V.ROOT, "docs", "debate", "agents", "upstairs")
A0, FROZEN = 1.0, -32.5
DGRID = np.arange(-0.2, 14.5, 0.03)                                     # model depth, L = 2 (a + d)
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1)         # extra delay of the facade


def run(side, z1, z2, part):
    import upstairs_image as U
    T = time.time()
    S = [s for s in U.scene() if not (s.tag in ("neighbour", "street", "car") or (s.tag == "garden" and s.name != "garden_front"))]
    seqs = U.sequences(S, side)
    house, length, D = U.side_frame(side)
    xs = np.arange(0.6, length - 0.6 + 1e-9, 0.25)[part::2]                # half the spots per run, each run under 60 s
    pairs = [(z1, z1), (z2, z2), (z1, z2)]
    P = np.zeros((len(xs), len(DGRID)))
    for i, s in enumerate(xs):
        for za, zb in pairs:
            acc = np.zeros(len(DGRID), complex)
            for off in (-0.05, 0.05):
                H, _ = U.echoes(house(s - off, A0, za), house(s + off, A0, zb), side, S, seqs, "VV", fb=40.0)
                acc += U.range_profile(H, 2 * (A0 + DGRID))
            P[i] += np.abs(acc / 2) ** 2 / len(pairs)
    np.savez_compressed(os.path.join(OUTDIR, f"noyard_{side}_{z1:g}_{z2:g}_p{part}.npz"), x=xs, M=(10 * np.log10(P + 1e-30) + 20 * np.log10(A0 + DGRID)).astype(np.float32))
    print(f"{side} {z1:g}/{z2:g}: {len(xs)} spots, {time.time() - T:.0f} s", flush=True)


near = lambda a, U_, m: np.any([(a > u[0] - m) & (a < u[1] + m) for u in U_] + [np.zeros(len(a), bool)], 0)


def on_at(A, T):
    """Crane's marks: a peak in depth above T, in a run of at least 0.8 m along the side."""
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); on = pk & (A > T)
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= 8:
                keep[g, j] = True
    return on & keep


def score():
    W = [w for w in V.WALLS if w["name"].startswith("f_") and w["axis"] == "y"]
    u = np.arange(0.5, V.OUT["depth"] - 0.5, 0.1); v = np.arange(0.6, float(os.environ.get("VMAX", 14.4)), 0.03)
    at = np.array([w["at"] for w in W])
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W])

    def side_map(side, rows):
        q = [np.load(os.path.join(OUTDIR, f"noyard_{side}_{rows}_p{p}.npz")) for p in (0, 1)]
        x = np.concatenate([a["x"] for a in q]); o = np.argsort(x); x = x[o]; M = np.concatenate([a["M"] for a in q])[o]
        true_d = DGRID - dO                                            # walls behind the facade
        out = np.zeros((len(u), len(v)))
        for k, p in enumerate(u):
            col = M[np.argmin(np.abs(x - p))]
            wall = col[(DGRID >= -0.15) & (DGRID <= 0.25)].max()      # outer wall's own echo at this spot
            grid = v if side == "west" else 15.0 - v
            out[k] = np.interp(grid, true_d, col, left=np.nan, right=np.nan) - wall
        return out

    def rate(A, T):
        i, j = np.nonzero(on_at(A, T))
        if not len(i):
            return 0.0, 0.0, 0.0
        wrong = (np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.0).min(1) > 0.3).mean()
        on = on_at(A, T)
        hit = sum((np.abs(v[on[k]] - at[n]) <= 0.2).any() for n in range(len(W)) for k in np.flatnonzero(has[n]))
        return hit / has.sum(), wrong, len(i) * 0.1

    print(f"upstairs inner walls parallel to west/east: {has.sum() * 0.1:.1f} m")
    for rows in ("4_4.3", "5.9_6.2"):
        A = np.nan_to_num(np.fmax(side_map("west", rows), side_map("east", rows)), nan=-999.0)
        best = (0.0, None, None)
        for T in np.arange(-70, 0, 0.5):
            s, w, d = rate(A, T)
            if d >= 1 and w <= 0.2 and s > best[0]:
                best = (s, T, w)
        r = {off: rate(A, FROZEN + off) for off in (-3, 0, 3)}
        print(f"rows {rows.replace('_', '/')} m: best at 20 % wrong {best[0]:.2f} (limit {best[1]} dB); "
              + "; ".join(f"limit {FROZEN + o:.1f} dB: shown {s:.2f}, wrong {w:.2f}, {d:.1f} m drawn" for o, (s, w, d) in r.items()))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))
    else:
        score()
