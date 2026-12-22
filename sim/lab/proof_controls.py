"""Controls that must fail, and the threshold chosen without the truth. Same data, image and scorer as proof_poserr.py.
ctl kinds: exact | noiseonly (no scene, only 1 uW noise) | shuftones | shufplaces | swapsides (west data used for east and back)
           | house<villa> (the G502 echoes scored against another villa's walls)
split: the scorer picks the best threshold knowing the true walls. Here it is picked on one half of each wall line and used
on the other half, at most 20 % wrong on the picking half.
Usage: taskset -c 1 nice -n 19 .venv/bin/python sim/lab/proof_controls.py ctl noiseonly shuftones | split exact"""
import importlib, os, sys
os.environ.setdefault("PAIRS", "west")
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from scipy.ndimage import maximum_filter1d
import proof_poserr as P
import claude_p1_score4 as S4

base_moved = P.moved


def ctl_get(s, kind):
    side = {"west": "east", "east": "west"}[s] if kind == "swapsides" else s
    q = dict(np.load(P.D % side))
    rng = np.random.default_rng(7)
    if kind == "noiseonly":
        q["H_hollow"] = np.zeros_like(q["H_hollow"])
    elif kind == "shuftones":
        q["H_hollow"] = q["H_hollow"][:, rng.permutation(q["H_hollow"].shape[1])]
    elif kind == "shufplaces":
        q["H_hollow"] = q["H_hollow"][rng.permutation(len(q["H_hollow"]))]
    p = f"{P.T}/raw_hollow_G502_{s}_moved.npz"
    np.savez(p, **q)
    _, x, d, M, _ = P.H.focus_side_fullband(p, "G502", s)
    os.remove(p)
    return x, d, M


def walls_of(villa):
    import villa as V
    old = os.environ.get("VILLA")
    os.environ["VILLA"] = villa; importlib.reload(V)
    wl = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]
    os.environ["VILLA"] = old; importlib.reload(V)
    return wl


def split(get, kind):
    """The team's scorer (claude_p1_score4.score), counted separately for the first and second half along each wall line."""
    V, Dp, dO = S4.V, S4.Dp, S4.dO
    TT = np.arange(3, 60, .5); C = np.zeros((2, len(TT), 3)); tot = np.zeros(2)
    for s1, s2, ax, La, Lc in [("west", "east", "y", Dp, 15.)]:
        u, v = np.arange(.5, La - .5, .1), np.arange(.6, Lc - .6, .03); B = []
        for s, far in ((s1, 0), (s2, 1)):
            x, d, M = get(s, kind)
            A = np.array([np.interp(Lc - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u])
            B.append(A - np.nanmedian(A))
        A = np.nan_to_num(np.fmax(*B), nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
        W = [w for w in S4.WL if w["axis"] == ax]; at = np.array([w["at"] for w in W])
        has = np.array([(u > w["a"]) & (u < w["b"]) & ~S4.near(u, w["doors"], 0) for w in W])
        half = (np.arange(len(u)) >= len(u) // 2).astype(int)
        for h in (0, 1):
            tot[h] += has[:, half == h].sum() * .1
        for t, T in enumerate(TT):
            on = pk & (A > T); band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
            for j in range(on.shape[1]):
                k = np.flatnonzero(band[:, j])
                for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
                    if len(g) >= 8:
                        keep[g, j] = True
            i, j = np.nonzero(on & keep)
            if not len(i):
                continue
            e = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.); w = e.min(1) > .3
            for h in (0, 1):
                m = half[i] == h
                hit = sum(int((np.abs(v[j][i == k] - at[n]) <= .2).any())
                          for n in range(len(W)) for k in np.flatnonzero(has[n] & (half == h)))
                C[h, t] += (hit * .1, m.sum() * .1, (w & m).sum() * .1)
    for a, b in ((0, 1), (1, 0)):
        h, d, wr = C[a].T
        ok = (wr <= .2 * np.maximum(d, 1e-9)) & (d >= .5)
        if not ok.any():
            print(f"split {kind:8s}: no threshold reaches 20 % wrong on half {a}"); continue
        t = np.flatnonzero(ok)[h[ok].argmax()]
        hb, db, wb = C[b, t]
        print(f"split {kind:8s}: threshold {TT[t]:.1f} dB picked on half {a} ({h[t] / tot[a]:.2f} shown, "
              f"{wr[t] / max(d[t], 1e-9):.2f} wrong) gives on half {b}: {hb / tot[b]:.2f} shown, {wb / max(db, 1e-9):.2f} wrong "
              f"({db:.1f} m drawn, {tot[b]:.1f} m of wall)")


if __name__ == "__main__":
    mode, kinds = sys.argv[1], sys.argv[2:]
    for k in kinds:
        if mode == "split":
            split(base_moved, k)
        elif k.startswith("house"):
            S4.WL = walls_of(k[5:])
            print(f"walls of {k[5:]} against G502 echoes:", end=" ")
            S4.score(base_moved, "exact")
            S4.WL = walls_of("G502")
        else:
            S4.score(ctl_get, k)
    os.rmdir(P.T)
