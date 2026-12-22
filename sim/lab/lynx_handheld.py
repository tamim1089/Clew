"""Walls from echo strength only, with wrong antenna positions. G502 east+west, 1.0 m, yard removed. Simulated.
Run: lynx_handheld.py <strength 0|1> <error rms cm> <ind|wander|keepdist> <draws> [limit]
ind = own error for every antenna position; wander = slow error along the walk (1 m length); keepdist = ind, but distance to wall right."""
import os, sys, inspect, json
os.environ.setdefault("TAG", "d100_noext_fb40"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C, neon_hood_reconstruct as H

STR, CM, KIND, DRAWS = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], int(sys.argv[4])
T_FIX = float(sys.argv[5]) if len(sys.argv) > 5 else None
rng_box = [None]

def pert(tx, rx):
    rng = rng_box[0]; s = CM / 100
    if s == 0: return tx, rx
    out = []
    if KIND == "wander":                       # one smooth offset along the walk, shared by both antennas
        gx = np.arange(-2, 18, .05); k = np.exp(-.5 * (np.arange(-3, 3.01, .05) / .7) ** 2)
        E = np.stack([np.convolve(rng.standard_normal(len(gx)), k, "same") for _ in range(3)], 1)
        E *= s / E.std(0)
        return tuple(a + np.stack([np.interp(a[:, 0], gx, E[:, i]) for i in range(3)], 1) for a in (tx, rx))
    for a in (tx, rx):
        u, inv = np.unique(a.round(4), axis=0, return_inverse=True)
        e = rng.standard_normal(u.shape) * s
        if KIND == "keepdist": e[:, 1] = 0
        out.append(a + e[inv.ravel()])
    return tuple(out)

src = inspect.getsource(H.focus_side_fullband)
THIN = float(os.environ.get("THIN", "1"))         # share of antenna pairs kept
TONE = float(os.environ.get("TONE", "0"))         # fixed random phase error per tone, degrees rms
subs = [("# Full-band Blackman-Harris", "tx, rx = pert(tx, rx)\n    kp = np.random.default_rng(9).random(len(tx)) < THIN; H, tx, rx = H[kp], tx[kp], rx[kp]\n    H = H * np.exp(1j * np.radians(TONE) * np.random.default_rng(5).standard_normal(H.shape[1]))\n    # Full-band Blackman-Harris"),
        ("y2 = 2.0 * (a_dist + Dj[None, :])", "y2 = 2.0 * Dj[None, :] - (t_k[:, 1] + r_k[:, 1])[:, None]")]
if STR:
    subs += [("np.add.at(acc, xb[ok_x], v[ok_x])", "np.add.at(acc, xb[ok_x], np.abs(v[ok_x]) ** 2)"),
             ("+= np.abs(box)**2", "+= np.abs(box)")]
for a, b in subs:
    assert a in src, a; src = src.replace(a, b)
ns = dict(H.__dict__); ns["pert"] = pert; ns["TONE"] = TONE; ns["THIN"] = THIN; exec(src, ns); focus = ns["focus_side_fullband"]

def marks():
    B = []
    for s in ("west", "east"):
        _, x, d, M, _ = focus(f"results/neon/raw_hollow_G502_{s}_{os.environ['TAG']}.npz", "G502", s)
        A = np.array([np.interp(15. - C.v if s == "east" else C.v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in C.u]); B.append(A - np.nanmedian(A))
    return np.nan_to_num(np.fmax(*B), nan=-999.)

def score(A, T, walls):
    h, d, w, tot = C.count(C.on_at(A, T), walls); return (h / tot if tot else 0.), (w / d if d else 0.), d

res = []
for n in range(DRAWS):
    rng_box[0] = np.random.default_rng(100 + n); A = marks()
    if T_FIX is None:                          # limit picked WITH the true plan, at most 20 % wrong
        best = (-1, None)
        for T in np.arange(1, 60, .5):
            sh, wr, d = score(A, T, C.WL)
            if d >= 1 and wr <= .2 and sh > best[0]: best = (sh, T)
        if best[1] is None: print(f"draw {n}: no limit gives at most 20 % wrong"); res.append((0, 0, 0, 0)); continue
        print(f"picked limit {best[1]} dB, shown {best[0]:.2f}"); T_use = best[1]
    else: T_use = T_FIX
    sh, wr, d = score(A, T_use, C.WL); mv = score(A, T_use, [dict(w, at=w["at"] + 2.5) for w in C.WL])[0]
    res.append((sh, wr, d, mv))
    if os.environ.get("SHUF"):
        on = C.on_at(A, T_use)
        for k in (1, 2, 3):
            h, dr, w, tot = C.count(on[np.random.default_rng(k).permutation(len(C.u))], C.WL); print(f"  places shuffled {k}: shown {h/tot:.2f}, wrong {w/dr:.2f}")
r = np.array(res)
print(f"{'strength' if STR else 'phase   '} {KIND:8s} {CM:4.1f} cm  limit {T_FIX}: shown {r[:,0].mean():.2f} ({r[:,0].min():.2f} to {r[:,0].max():.2f}), wrong {r[:,1].mean():.2f} ({r[:,1].min():.2f} to {r[:,1].max():.2f}), drawn {r[:,2].mean():.1f} m, walls moved 2.5 m {r[:,3].mean():.2f}, draws {DRAWS}")
