"""Can the radar read the outer wall's loss from the wall's own echo? Fit of the slab formula (front and back face of a 20 cm wall) to the outer wall echo of the small scan copies. Free: permittivity, loss at 3.2 GHz, strength, phase, distance. Simulated walls, and the same with made-up errors.
Usage: VILLA=G501 python sim/lab/damp_read.py"""
import os, sys, glob; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from up_subtract import C0, tones, spec
from scan_small import wide
from scipy.optimize import least_squares
E0 = 8.8541878128e-12; N = V.HB_D
def slab(f, eps, loss, t=.2):
    """Echo of a slab, normal incidence; loss = one-way dB at 3.2 GHz, conductivity follows f^0.268 as in sim/villa.py."""
    s = loss / 8.686 / t * 2 * np.sqrt(eps) / 376.73 * (f / 3.2e9) ** N; n = np.sqrt(eps - 1j * s / (2 * np.pi * f * E0)); r = (1 - n) / (1 + n); p = np.exp(-2j * np.pi * f * n * t / C0); return r * (1 - p ** 2) / (1 - r ** 2 * p ** 2)
def behind(a, h): return float(np.hypot(a, h) - a)      # wall plus ground, h = middle height of the pair
def fit(R, F, W, D=None):
    """R tones x band, W weight. Best of several starts. D: distance of the wall plus ground echo behind the wall's own; its strength and phase are then free too (since 2026-12-22 11:55)."""
    f = F.ravel(); y = R.ravel(); w = W.ravel(); y = y / np.abs(y).max(); best = None
    def res(p, full=False):
        m = slab(f, p[0], p[1]) * np.exp(-4j * np.pi * (f - 3.2e9) * p[2] * 1e-2 / C0); B = w[:, None] * np.stack([m] + ([m * np.exp(-4j * np.pi * f * D / C0)] if D else []), 1); e = w * y - B @ np.linalg.lstsq(B, w * y, rcond=None)[0]; return np.r_[e.real, e.imag]
    for e0 in (2.6, 3.4, 4.4):
        for l0 in (12., 22.):
            q = least_squares(res, (e0, l0, 0.), bounds=((1.5, 3, -5), (9, 60, 5)), x_scale=(.3, 3, .3))
            if best is None or q.cost < best.cost: best = q
    return best.x, np.sqrt(2 * best.cost) / np.linalg.norm(w * y)
def ground():
    """Made-up slabs with a ground echo of -25 dB and a -40 dB error: loss read when the ground echo is ignored, cut off by depth, or fitted."""
    from up_subtract import pic
    f = tones(np.array([1.6, 2.4, 3.2, 4., 4.8]) * 1e9, 33); w = np.hanning(len(f) + 2)[1:-1][:, None] * np.ones_like(f); d = np.arange(-1, 2.5, .03); rng = np.random.default_rng(2)
    for h in (.35, .5, .65, 1.5, 1.8, 2.0, 2.3):
        D = behind(1.83, h); v = []
        for loss in (10, 14, 18, 24):
            for _ in range(6):
                m = slab(f, 3.4, loss); n = sum((rng.normal() + 1j * rng.normal()) * np.exp(-4j * np.pi * f * a / C0) for a in rng.uniform(-.1, .5, 12)); n *= .01 * np.linalg.norm(m) / np.linalg.norm(n); y = m + n; g = y + .056 * np.exp(1j * rng.uniform(-.4, .4)) * m * np.exp(-4j * np.pi * f * D / C0); P = pic(g * w, d, f); k = d < max(D - .15, .45); v.append([fit(q, f, w, t)[0][1] - loss for q, t in ((y, None), (g, None), (spec(P[k], d[k], f) / w, None), (g, D))])
        v = np.abs(v); print(f"height {h}: ground {D:.2f} m behind; loss misses, middle / one in ten: " + "; ".join(f"{t} {np.median(v[:, i]):.1f} / {np.percentile(v[:, i], 90):.1f} dB" for i, t in enumerate(("no ground echo", "ignored", "cut", "fitted"))), flush=True)
if __name__ == "__main__":
    o = V.HB_EPS * V.EPSF["out"]; T = 8.686 * .2 * V.HB_SIG["out"] * 376.73 / 2 / np.sqrt(o); print(f"{os.environ['VILLA']} true (outer wall): permittivity {o:.2f}, loss one way at 3.2 GHz {T:.1f} dB, of it damp part drawn as {V.HARD_INFO['damp_db']} dB before the +-15 % spread")
    keep = []
    if "ground" in sys.argv: ground(); sys.exit()
    for fn in sorted(glob.glob(f"results/oneside/around/profile/{os.environ['VILLA']}_*.npz")):
        q = np.load(fn); A, x = wide(q["S"], q["x"]); d, F = q["d"], tones(q["f"] * 1e9); g = d < 1.0; w = np.hanning(len(F) + 2)[1:-1][:, None]; R = spec(A[:, :, g].astype(complex), d[g], F) / w * F / 3.2e9; r = []        # x f: a mirror echo between equal antennas falls as 1/f
        for z in range(len(R)):
            for i in range(8, len(x) - 8, 24): r.append(np.r_[fit(R[z, i], F, w * np.ones_like(F))].astype(object) if 0 else (lambda a: (*a[0], a[1]))(fit(R[z, i], F, w * np.ones_like(F), behind(float(q['dist']), float(q['z'][z].mean()))))); keep.append((R[z, i], F, w))
        r = np.array(r); print(f"  {os.path.basename(fn):22s} {len(r)} places: permittivity {np.median(r[:, 0]):.2f}, loss {np.median(r[:, 1]):.1f} dB (middle half {np.percentile(r[:, 1], 25):.1f} to {np.percentile(r[:, 1], 75):.1f}), left over {20 * np.log10(np.median(r[:, 3])):.0f} dB", flush=True)
    f = tones(np.array([1.6, 2.4, 3.2, 4., 4.8]) * 1e9); w = np.hanning(len(f) + 2)[1:-1][:, None] * np.ones_like(f); rng = np.random.default_rng(1)
    print("made-up walls (slab formula) with a smooth unknown error in the echo, like rough render or an antenna that is not calibrated; loss read, middle and middle half of 16:")
    for loss in (10, 14, 18, 24):
        for err in (-60, -50, -40, -30):
            v = []
            for _ in range(16):
                n = sum((rng.normal() + 1j * rng.normal()) * np.exp(-4j * np.pi * f * a / C0) for a in rng.uniform(-.1, .5, 12)); m = slab(f, 3.4, loss); n *= 10 ** (err / 20) * np.linalg.norm(m) / np.linalg.norm(n); v.append(fit(m + n, f, w)[0][1])
            print(f"  true {loss} dB, error {err} dB: {np.median(v):.1f} ({np.percentile(v, 25):.1f} to {np.percentile(v, 75):.1f})", flush=True)
