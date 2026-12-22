"""Owl's rule, tested: keep a wall mark only when the opposite side hears it too. Same data, image, marks and wall counting
as the team scorer (claude_p1_score4.score, union of west and east). Simulated G502, 1.0 m, west + east only.
  union          the team's rule: the stronger of the two sides
  confirmed +-t  a union mark is kept only if both sides are over the same threshold within +-t m in depth
  weaker side    the image is the weaker of the two sides before any mark is made
  soft m dB      as confirmed +-0.3 m, but the witness side may be m dB under the threshold
Then splits the union marks at the best 20 % threshold into "heard by both sides" and "heard by one side".
The threshold is picked with the truth, as the team scorer does; this is the same for every rule.
Usage: taskset -c 1 nice -n 19 .venv/bin/python sim/lab/proof_witness.py noext|none"""
import os, sys
os.environ.setdefault("PAIRS", "west")
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from scipy.ndimage import maximum_filter1d
import claude_p1_score4 as S4
import neon_hood_reconstruct as H

u, v = np.arange(.5, S4.Dp - .5, .1), np.arange(.6, 15. - .6, .03)
W = [w for w in S4.WL if w["axis"] == "y"]
at = np.array([w["at"] for w in W])
has = np.array([(u > w["a"]) & (u < w["b"]) & ~S4.near(u, w["doors"], 0) for w in W])
tot = has.sum() * .1
TT = np.arange(0, 60, .5)


def images(tag):
    B = []
    for s, far in (("west", 0), ("east", 1)):
        _, x, d, M, _ = H.focus_side_fullband(f"results/neon/raw_hollow_G502_{s}_d100_{tag}_fb40.npz", "G502", s)
        A = np.array([np.interp(15. - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u])
        B.append(np.nan_to_num(A - np.nanmedian(A), nan=-999.))
    return B


def marks(A, T):
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
    on = pk & (A > T)
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
    keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= 8:
                keep[g, j] = True
    return np.nonzero(on & keep)


def count(i, j):
    wrong = (np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1) > .3).sum() * .1
    hit = sum(int((np.abs(v[j][i == k] - at[n]) <= .2).any()) for n in range(len(W)) for k in np.flatnonzero(has[n])) * .1
    return hit, len(i) * .1, wrong


def run(tag):
    west, east = images(tag)
    union = np.maximum(west, east)
    wide = {t: np.minimum(maximum_filter1d(west, k, axis=1), maximum_filter1d(east, k, axis=1))
            for t, k in ((0, 1), (.15, 11), (.3, 21))}
    rules = [("union (team)", union, None, 0)] + [(f"confirmed +-{t} m", union, o, 0) for t, o in wide.items()]
    rules.append(("weaker side", np.minimum(west, east), None, 0))
    rules += [(f"soft {m} dB", union, wide[.3], m) for m in (6, 12)]
    if os.environ.get("ONLY"):
        rules = [r for r in rules if r[0].startswith(os.environ["ONLY"])]
    best20 = None
    for name, A, other, soft in rules:
        rows = []
        for T in TT:
            i, j = marks(A, T)
            if other is not None:
                ok = other[i, j] > T - soft
                i, j = i[ok], j[ok]
            if len(i) * .1 >= 1:
                rows.append((*count(i, j), T))
        out = []
        for lim in (.5, .2, .1, .01):
            fit = [r for r in rows if r[2] <= lim * r[1]]
            out.append(max(fit, key=lambda r: r[0]) if fit else (0., 0., 0., None))
        if other is None and best20 is None:
            best20 = out[1][3]
        print(f"{tag:6s} {name:18s}: shown at wrong up to 0.50/0.20/0.10/0.01  " + "/".join(f"{r[0] / tot:.2f}" for r in out)
              + f"   at 0.20: {out[1][1]:.1f} m drawn, {out[1][2]:.1f} m wrong ({tot:.1f} m of wall)", flush=True)
    if os.environ.get("ONLY"):
        return
    if best20 is None:
        print(f"{tag:6s} no union threshold reaches 20 % wrong")
        return
    i, j = marks(union, best20)
    for t in (.15, .3):
        heard = wide[t][i, j] > best20
        for label, m in (("both sides", heard), ("one side", ~heard)):
            h, d, wr = count(i[m], j[m])
            print(f"{tag:6s} +-{t} m  union marks heard by {label:10s}: {d:4.1f} m drawn, {wr / max(d, .1):.2f} wrong, {h / tot:.2f} of the wall")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        run(a)
