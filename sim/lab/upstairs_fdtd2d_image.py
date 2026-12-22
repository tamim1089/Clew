"""Focus the 13 x 13 traces of upstairs_fdtd2d.py on corner points (two bounces) and on level wall planes. SIMULATED (2D).
Signal = full run minus run without inner walls. Clutter = the run without inner walls (yard, neighbour, ground,
facade, slabs, ceilings). Both focused the same way, so the difference in dB says whether the wall can be heard over
what is there without it. Uses whatever sources are saved (all 13 receivers always). CASE=grid compares fullgrid with baregrid (metal ceiling grid), CASE=hard fullhard with barehard (worst ceiling), CASE=atcopy atcopy with bare. The yard-only run is taken off all of them.
Usage: OUT=<folder with the .npy> python upstairs_fdtd2d_image.py <g|u> [picture.png]"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upstairs_fdtd2d import C0, HS, OUT, UA, ZS

stack = sys.argv[1]
DT2 = 2 * 0.68 * HS[stack] / C0
za = ZS[stack]
T0, EPS, TW = 1.4e-9, 3.5 * 0.891, 0.2


G = os.environ.get("CASE", "")
NAMES = {"": ("full", "bare"), "grid": ("fullgrid", "baregrid"), "hard": ("fullhard", "barehard"), "atcopy": ("atcopy", "bare")}[G]
SRC = [k for k in range(13) if all(os.path.exists(os.path.join(OUT, f"fd_{stack}_{c}_{k}.npy")) for c in NAMES + ("yard",))]


def load(case):
    d = np.stack([np.load(os.path.join(OUT, f"fd_{stack}_{case}_{k}.npy")) for k in SRC])        # source, time, receiver
    n = d.shape[1]
    nf = 4 * n
    S = np.fft.fft(d, nf, axis=1)
    S[:, nf // 2 + 1:] = 0
    S[:, 1:nf // 2] *= 2
    return np.fft.ifft(S, axis=1)                                                                  # analytic signal


full, bare = load(NAMES[0]), load(NAMES[1])
bare = bare - load("yard")                              # no direct wave and no echo from straight behind
full = full - load("yard")
w = np.hanning(15)[1:-1]
W = np.outer(w[SRC], w)


def extra(du, dz):
    """added path for one crossing of the 0.2 m facade at the angle of this leg"""
    th = np.arctan2(np.abs(dz), du)
    return TW * (np.sqrt(np.maximum(EPS - np.sin(th) ** 2, 0.1)) - np.cos(th))


def focus(data, u, z, kind):
    """image value at point(s). kind 'corner': wall + slab retro path. kind 'level': flat upright wall at u."""
    u, z = np.atleast_1d(u).astype(float), np.atleast_1d(z).astype(float)
    ai, aj = za[SRC][:, None, None], za[None, :, None]                                             # source, receiver
    U_, Z_ = u[None, None, :], z[None, None, :]
    if kind == "corner":
        L = np.sqrt((2 * UA - 2 * U_) ** 2 + (ai + aj - 2 * Z_) ** 2)
        L = L + extra(U_ - UA, Z_ - ai) + extra(U_ - UA, Z_ - aj)
    else:
        L = np.sqrt((2 * (U_ - UA)) ** 2 + (aj - ai) ** 2)
        L = L + 2 * extra(2 * (U_ - UA), aj - ai) * (U_ > 0.1)        # the house face itself has no wall to cross
    idx = (L / C0 + T0) / DT2
    n = data.shape[1]
    i0 = np.clip(idx.astype(int), 0, n - 2)
    f = idx - i0
    s = np.arange(len(SRC))[:, None, None]
    r = np.arange(13)[None, :, None]
    val = (1 - f) * data[s, i0, r] + f * data[s, i0 + 1, r]
    return (val * W[:, :, None]).sum((0, 1)) / W.sum() * np.sqrt(L.mean((0, 1)))                   # 2D spreading taken out


ref = np.abs(focus(bare, 0.0, float(za.mean()), "level"))[0]
db = lambda x: 20 * math.log10(x / ref + 1e-12)


def cell(u, z, kind, du=0.12, dz=0.12):
    uu, zz = np.meshgrid(u + np.arange(-du, du + 1e-9, 0.02), z + np.arange(-dz, dz + 1e-9, 0.02))
    sig = np.abs(focus(full - bare, uu.ravel(), zz.ravel(), kind)).max()
    clu = np.abs(focus(bare, uu.ravel(), zz.ravel(), kind)).max()
    return db(sig), db(clu)


CORNERS = dict(g=[("g_y_street0 1.63 m", 1.58, 3.3, 2.763)], u=[("f_y_street1 2.98 m", 2.93, 6.8, 6.263), ("f_y_street2 5.58 m", 5.53, 6.8, 6.263)])
zm = float(za.mean())
print(f"{len(SRC)} of 13 sources{', ' + G if G else ''}; stick {za[0]:.2f} to {za[-1]:.2f} m, 1.0 m out; dB against the house wall straight ahead; wall heard = signal minus clutter in the same cell")
if G == "atcopy":
    CORNERS["g"] = [("wall at 2.08 m (copy)", 2.08, 3.3, 2.763)]
for name, u, zc, zh in CORNERS[stack]:
    for label, (s, c) in (("level look at wall depth", cell(u, zm, "level", 0.06, 0.0)),
                          ("corner with slab", cell(u, zc, "corner")),
                          ("corner with hung ceiling", cell(u, zh, "corner"))):
        print(f"  {name:20s} {label:26s}: signal {s:6.1f}, clutter {c:6.1f} -> {s - c:+6.1f} dB")

# false walls: the strongest corner-focused value of the clutter alone at ceiling height, away from the real wall
ug = np.arange(0.5, 2.9, 0.02)
for zc in (3.3, 2.763) if stack == "g" else (6.8, 6.263):
    away = ug[np.abs(ug - CORNERS[stack][0][1]) > 0.2]
    j = np.abs(focus(bare, away, np.full(len(away), zc), "corner"))
    w_ = np.abs(focus(full, np.array([CORNERS[stack][0][1]]), np.array([zc]), "corner"))[0]
    print(f"  ceiling height {zc}: strongest clutter alone {db(j.max()):6.1f} dB at u = {away[j.argmax()]:.2f} m; the real wall cell with the wall {db(w_):6.1f} dB")
# the same test for the level look: the strongest clutter alone at another depth
away = ug[np.abs(ug - CORNERS[stack][0][1]) > 0.2]
j = np.abs(focus(bare, away, np.full(len(away), zm), "level"))
w_ = np.abs(focus(full, np.array([CORNERS[stack][0][1]]), np.array([zm]), "level"))[0]
print(f"  level look: strongest clutter alone {db(j.max()):6.1f} dB at u = {away[j.argmax()]:.2f} m; the real wall cell with the wall {db(w_):6.1f} dB")
if len(sys.argv) > 2:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ug = np.arange(0.3, (3.0 if stack == "g" else 6.3), 0.025)
    zg = np.arange((0.3 if stack == "g" else 3.6), (4.0 if stack == "g" else 7.2), 0.025)
    fig, ax = plt.subplots(2, 1, figsize=(7, 8), constrained_layout=True)
    for a, (title, data) in zip(ax, (("with the inner walls", full), ("without the inner walls", bare))):
        img = np.zeros((len(zg), len(ug)))
        for j, z in enumerate(zg):
            img[j] = np.abs(focus(data, ug, np.full(len(ug), z), "corner"))
        a.imshow(20 * np.log10(img / ref + 1e-9), origin="lower", extent=[ug[0], ug[-1], zg[0], zg[-1]], vmin=-70, vmax=-20, cmap="magma", aspect="auto")
        for name, u, zc, zh in CORNERS[stack]:
            a.plot(u, zc, "o", mfc="none", mec="white", ms=14)
        a.set_title(f"corner focusing, {title}")
        a.set_xlabel("depth behind the east wall (m)")
        a.set_ylabel("height (m)")
    fig.savefig(sys.argv[2], dpi=110)
    print("picture:", sys.argv[2])
