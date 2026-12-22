"""One-change tests on the G502 wall scan (east+west, 1.0 m, yard removed, today's phase pipeline, limit held at 33 dB). Simulated.
Run: lynx_walls.py tones|errors|outline|compare"""
import os, sys, inspect
os.environ.setdefault("TAG", "d100_noext_fb40"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H
T = 33.0; u, v, W = C.u, C.v, C.WL
hook = {"f": lambda Hx, tx, rx, freqs, s: (Hx, tx, rx, freqs)}
src = inspect.getsource(H.focus_side_fullband)
for a, b in (("nf = len(freqs)", "H, tx, rx, freqs = hook['f'](H, tx, rx, freqs, side)\n    nf = len(freqs)"),
             ("y2 = 2.0 * (a_dist + Dj[None, :])", "y2 = 2.0 * Dj[None, :] - (t_k[:, 1] + r_k[:, 1])[:, None]")):
    assert a in src; src = src.replace(a, b)
ns = dict(H.__dict__); ns["hook"] = hook; exec(src, ns); focus = ns["focus_side_fullband"]
def sides(mod=None):
    hook["f"] = mod or (lambda Hx, tx, rx, freqs, s: (Hx, tx, rx, freqs)); B = []
    for s in ("west", "east"):
        _, x, d, M, _ = focus(f"results/neon/raw_hollow_G502_{s}_{os.environ['TAG']}.npz", "G502", s)
        A = np.array([np.interp(15. - v if s == "east" else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
    return B
fill = lambda A: np.nan_to_num(A, nan=-999.)
def at_limit(A, t):
    h, d, w, tot = C.count(C.on_at(A, t), W); return (h / tot if tot else 0.), w, d
def sc(B):
    A = fill(np.fmax(*B)); held = at_limit(A, T)
    best = max([at_limit(A, t) for t in np.arange(3, 60, .5)], key=lambda r: r[0] if r[2] >= 1 and r[1] <= .2 * r[2] else -1)
    return held + (best[0],)
def say(name, rows):
    r = np.array(rows); print(f"{name:40s} shown {r[:,0].mean():.3f} ({r[:,0].min():.2f} to {r[:,0].max():.2f}), wrong {r[:,1].mean():.2f} m ({r[:,1].min():.1f} to {r[:,1].max():.1f}) of {r[:,2].mean():.1f} m drawn; own limit at most 20 % wrong: shown {r[:,3].mean():.3f}", flush=True)
def blank(mask_of):
    def f(Hx, tx, rx, freqs, s):
        Hx = Hx.copy(); Hx[:, mask_of(freqs)] = 0; return Hx, tx, rx, freqs
    return f
what = sys.argv[1]
if what == "tones":
    say("as today", [sc(sides())])
    say("2.4 to 2.4835 GHz blanked", [sc(sides(blank(lambda f: (f >= 2.4e9) & (f <= 2.4835e9))))])
    for frac in (.1, .2):
        say(f"random {int(frac*100)} % of tones blanked, 3 draws", [sc(sides(blank(lambda f, n=n: np.random.default_rng(n).random(len(f)) < frac))) for n in range(3)])
    def fill_gap(mask_of):
        def f(Hx, tx, rx, freqs, s):
            m = mask_of(freqs); tau = np.hypot(np.linalg.norm(rx[:, [0, 2]] - tx[:, [0, 2]], axis=1), 2.0) / 299792458.
            D = Hx * np.exp(2j * np.pi * freqs[None, :] * tau[:, None]); Hx = Hx.copy()
            for i in range(len(Hx)):
                D_i = np.interp(freqs[m], freqs[~m], D[i, ~m].real) + 1j * np.interp(freqs[m], freqs[~m], D[i, ~m].imag)
                Hx[i, m] = D_i * np.exp(-2j * np.pi * freqs[m] * tau[i])
            return Hx, tx, rx, freqs
        return f
    say("2.4 GHz gap filled from neighbours", [sc(sides(fill_gap(lambda f: (f >= 2.4e9) & (f <= 2.4835e9))))])
    say("10 % random gaps filled from neighbours", [sc(sides(fill_gap(lambda f, n=n: np.random.default_rng(n).random(len(f)) < .1))) for n in range(3)])
elif what == "errors":
    def tone(deg, n):
        def f(Hx, tx, rx, freqs, s):
            rng = np.random.default_rng(n + (s == "east") * 50); return Hx * np.exp(1j * np.radians(deg) * rng.standard_normal(len(freqs))), tx, rx, freqs
        return f
    def ant(n, channels):
        def f(Hx, tx, rx, freqs, s):
            rng = np.random.default_rng(n + (s == "east") * 50); g = np.ones(len(Hx), complex)
            for a in (tx, rx):
                inv = np.unique(a.round(4), axis=0, return_inverse=True)[1].ravel()
                if channels: inv = inv % channels
                m = inv.max() + 1
                g *= (10 ** (.5 * rng.standard_normal(m) / 20) * np.exp(1j * np.radians(5) * rng.standard_normal(m)))[inv]
            return Hx * g[:, None], tx, rx, freqs
        return f
    for deg in (0.3, 1, 5):
        say(f"fixed phase error per tone {deg} deg rms", [sc(sides(tone(deg, n))) for n in range(3)])
    say("5 deg 0.5 dB per antenna place", [sc(sides(ant(n, 0))) for n in range(3)])
    say("5 deg 0.5 dB, 8 channels reused", [sc(sides(ant(n, 8))) for n in range(3)])
elif what == "outline":
    def shift(e, turn=False):
        def f(Hx, tx, rx, freqs, s):
            tx, rx = tx.copy(), rx.copy()
            for a in (tx, rx): a[:, 1] += e * ((a[:, 0] - a[:, 0].mean()) / np.ptp(a[:, 0]) if turn else 1.)
            return Hx, tx, rx, freqs
        return f
    for e in (.05, -.05, .2, -.2): say(f"outline shifted {e*100:+.0f} cm", [sc(sides(shift(e)))])
    for e in (.05, .2): say(f"outline turned, {e*100:.0f} cm end to end", [sc(sides(shift(e, True)))])
elif what == "compare":
    def only(lo=None, z=None):
        def f(Hx, tx, rx, freqs, s):
            if z is not None:
                m = np.isclose(tx[:, 2], z, atol=.05) & np.isclose(rx[:, 2], z, atol=.05); return Hx[m], tx[m], rx[m], freqs
            k = freqs < 3.2e9 if lo else freqs >= 3.2e9
            return Hx[:, k], tx, rx, freqs[k]
        return f
    Wy = [w for w in W if w["axis"] == "y"]
    def peaks(A, B, name):
        diff = []
        for w in Wy:
            for k in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], .3)):
                j = np.flatnonzero(np.abs(v - w["at"]) <= .3)
                if np.isfinite(A[k, j]).any() and np.isfinite(B[k, j]).any():
                    a, b = j[np.nanargmax(A[k, j])], j[np.nanargmax(B[k, j])]
                    if min(A[k, a], B[k, b]) > 12: diff.append(v[b] - v[a])
        d = np.array(diff) * 100; print(f"{name}: depth difference at {len(d)} true wall places: median {np.median(d):+.1f} cm, median size {np.median(np.abs(d)):.1f} cm, 9 in 10 under {np.percentile(np.abs(d), 90):.1f} cm")
    lo, hi = sides(only(lo=True)), sides(only(lo=False)); peaks(fill(np.fmax(*lo)), fill(np.fmax(*hi)), "upper half band minus lower")
    r20, r23 = (np.fmax(*sides(only(z=z))) for z in (2.0, 2.3)); peaks(r20, r23, "row 2.3 minus row 2.0")
    a, b = C.on_at(fill(r20), T - 6), C.on_at(fill(r23), T - 6); base = C.on_at(fill(np.fmax(*sides())), T)
    _, at, has, hd = C.truth(W); i, j = np.nonzero(base); e = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1)
    both = np.array([(np.abs(v[a[k]] - v[n]) <= .2).any() and (np.abs(v[b[k]] - v[n]) <= .2).any() for k, n in zip(i, j)])
    print(f"marks seen again in both rows (6 dB lower limit): true {both[e <= .3].mean():.2f} of {(e <= .3).sum()}, false {both[e > .3].mean() if (e > .3).any() else 0:.2f} of {(e > .3).sum()}")
    west, east = sides(); peaks(west, east, "east side minus west side")
