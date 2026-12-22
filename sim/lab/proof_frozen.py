"""The wall score with the threshold frozen. The team scorer picks its threshold knowing the true walls. Here it is picked
once on G502 (most wall shown at 20 % wrong) and then used on other villas, where the truth only scores.
Same image and marks as claude_p1_score4.score (union of west and east), 1.0 m, yard removed. Simulated.

Needs results/neon/raw_hollow_<villa>_{west,east}_d100_noext_fb40.npz. For a new villa, on the GPU (about 5 min a side):
  python3 sim/lab/neon_hood_test.py G503 west 1.0 40 d100_noext_fb40 no_ext_bound     (and east, and G504)
Usage: taskset -c 1 nice -n 19 .venv/bin/python sim/lab/proof_frozen.py G502 G503 G504"""
import importlib, os, sys
os.environ.setdefault("PAIRS", "west")
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from scipy.ndimage import maximum_filter1d
import villa as V
import neon_hood_reconstruct as H

TT = np.arange(0, 60, .5)


def truth(villa):
    os.environ["VILLA"] = villa; importlib.reload(V)
    wl = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]
    dp = V.OUT["depth"]
    os.environ["VILLA"] = "G502"; importlib.reload(V)
    return wl, dp


def load(villa):
    wl, dp = truth(villa)
    u, v = np.arange(.5, dp - .5, .1), np.arange(.6, 15. - .6, .03)
    B = []
    for s, far in (("west", 0), ("east", 1)):
        _, x, d, M, _ = H.focus_side_fullband(f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz", villa, s)
        A = np.array([np.interp(15. - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u])
        B.append(A - np.nanmedian(A))
    A = np.nan_to_num(np.fmax(*B), nan=-999.)
    at = np.array([w["at"] for w in wl])
    near = lambda U, m: np.any([(u > a - m) & (u < b + m) for a, b in U] + [np.zeros(len(u), bool)], 0)
    has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(w["doors"], 0) for w in wl])
    return A, v, at, has


def score(A, v, at, has, T):
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
    on = pk & (A > T)
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
    keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= 8:
                keep[g, j] = True
    i, j = np.nonzero(on & keep)
    wrong = (np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1) > .3).sum() * .1
    hit = sum(int((np.abs(v[j][i == k] - at[n]) <= .2).any()) for n in range(len(at)) for k in np.flatnonzero(has[n])) * .1
    return hit / max(has.sum() * .1, .1), wrong / max(len(i) * .1, .1), len(i) * .1


if __name__ == "__main__":
    pick, *others = sys.argv[1:]
    A, v, at, has = load(pick)
    rows = [(*score(A, v, at, has, T), T) for T in TT]
    shown, wrong, drawn, T = max((r for r in rows if r[1] <= .2 and r[2] >= 1), key=lambda r: r[0])
    print(f"{pick}: threshold {T:.1f} dB picked with the truth: {shown:.2f} shown, {wrong:.2f} wrong, {drawn:.1f} m drawn")
    for villa in others:
        try:
            B = load(villa)
        except FileNotFoundError as e:
            print(f"{villa}: no scan yet ({e.filename}); see the trace command at the top of this file")
            continue
        shown, wrong, drawn = score(*B, T)
        print(f"{villa}: frozen {T:.1f} dB: {shown:.2f} shown, {wrong:.2f} wrong, {drawn:.1f} m drawn, {B[3].sum() * .1:.1f} m of wall")
