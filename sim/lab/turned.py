"""Take the neighbour's copies out with a second walk whose antennas look at the neighbour (around_turned.py). Prediction by physics, no fitted number. Simulated.
After Verschuur, Berkhout, Wapenaar 1992, Adaptive surface-related multiple elimination, Geophysics 57(9), 1166 (read in full 2026-12-22, https://basin.earth.ncu.edu.tw/Course/SeminarII/, copy of the paper): a multiple is the data run through the data once more with the reflecting surface in between; theirs then fits one slow scale per frequency by least energy (FIT=1 here, one complex number per copy and height pair).
a: antenna to own wall, N: own wall to neighbour. R_o(place, tone): own wall's echo in the normal walk, R_t: neighbour's echo in the turned walk, both with their distance taken off.
own reflection r = R_o 2a / c, c = field gain x wavelength(3.2 GHz) / 4 pi (the simulator keeps one wavelength; checked: r = -10.9 dB, slab formula -10.8)
copy at N:   both ends N + a from the neighbour: R_t moved from N - a to N + a, times (N - a)/(N + a), times r squared
copy at N-a: one end N - a, one N + a (mean length N; the bend of the wave belongs to the distance 2(N-a)(N+a)/2N), times (N - a)/N, times r, times 2 BACK (either antenna hears it from behind, FB_DB 20 in all scans)
Moved = back-propagation along the walk, view from above (2D bend, 3D spreading). Height is not handled: the neighbour's window ends at 2.2 m, the garden wall at 1.96 m, the antennas stand at 2.0 and 2.3 m.
Usage: python turned.py test   (made-up neighbour)   | VILLA=G502 python turned.py west <raw turned scan>"""
import os, sys; os.environ.setdefault("VILLA", "G502"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from up_subtract import spec, pic, tones, subtract, C0
GAIN = 10 ** .8 / np.sqrt(10 ** 1.4); LAM = C0 / 3.2e9; CC = GAIN * LAM / 4 / np.pi; BACK = 10 ** (-20 / 20); GATE = (-.3, .42); SC = C0 / 2 / .03 / 8e6      # SC: sum of depth and tone steps, takes spec() to the strength of one tone
win = lambda F: np.hanning(len(F) + 2)[1:-1][:, None]
def move(R, x, F, D0, D1, pad=4., edge=.6):
    """zero-offset echo (place, tone, band) from distance D0 to D1 of the reflector, own distance taken off before and after"""
    dx = x[1] - x[0]; m = int(pad / dx); t = np.clip(np.minimum(x - x[0], x[-1] - x) / edge, 0, 1); t = np.sin(np.pi / 2 * t) ** 2; B = R[[0]] * 0 + np.concatenate([np.repeat(R[:1], m, 0), R, np.repeat(R[-1:], m, 0)]); ramp = np.sin(np.pi / 2 * np.clip(np.arange(len(B)) / m, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip(np.arange(len(B))[::-1] / m, 0, 1)) ** 2; B = B * ramp[:, None, None]      # beyond the ends the last place is repeated and faded
    q = 2 * np.pi * np.fft.fftfreq(len(B), dx)[:, None, None]; k = 4 * np.pi * F / C0; ok = np.abs(q) < .7 * k; ph = np.where(ok, np.sqrt(np.maximum(k ** 2 - q ** 2, 0)) - k, 0); return np.fft.ifft(np.fft.fft(B, axis=0) * np.where(ok, np.exp(-1j * ph * (D1 - D0)), 0), axis=0)[m:m + len(R)]
def predict(So, St, x, d, F, a, N):
    """So normal, St turned walk (pair, place, depth, band), both divided by the pair weights; depth 0 = own wall / neighbour's face. -> pictures of the copies at N-a, N"""
    g = np.abs(d) < .3; h = (d > GATE[0]) & (d < GATE[1]); w = win(F); A, B = np.zeros_like(So), np.zeros_like(So); D0 = N - a
    for i in range(len(So)):
        r = spec(So[i][:, g], d[g], F) / w / SC * 2 * a / CC; T = spec(St[i][:, h], d[h], F) / w
        A[i] = pic(w * move(T, x, F, D0, 2 * D0 * (N + a) / (2 * N)) * D0 / N * r * 2 * BACK * np.exp(-4j * np.pi * F * (N - a) / C0), d, F); B[i] = pic(w * move(T, x, F, D0, N + a) * D0 / (N + a) * r ** 2 * np.exp(-4j * np.pi * F * N / C0), d, F)
    A[:, :, np.abs(d - N + a) > .45] = 0; B[:, :, np.abs(d - N) > .45] = 0; return A, B      # only near the copy, as today's removal does; else the band edges add energy at other depths
def fit(S, P, d, D, half=.25):
    """one complex number for each height pair, the least energy left at depth D"""
    k = np.abs(d - D) < half; return np.stack([p * (np.vdot(p[:, k], s[:, k]) / np.vdot(p[:, k], p[:, k])) for s, p in zip(S, P)])
def level(S, d, D, ref): return 20 * np.log10(np.sqrt((np.abs(S[:, :, np.abs(d - D) <= .1].sum(-1)) ** 2).mean(0)).max(1) + 1e-30) - ref
def made(x, d, F, a, N, dist=0., along=0., seed=0):
    """made-up walks past an own wall and a neighbour with a coated window, Kirchhoff sum along the wall, one height pair. dist, along: error of the turned walk (m)"""
    u = np.arange(x[0] - 6, x[-1] + 6, .01); rho = np.where((u > 4.565) & (u < 6.367), -.96, -.28); w = win(F); fl = F.T.ravel(); k = 2 * np.pi * fl / C0; o = -.285 * np.ones(len(fl))
    def echo(xs, r1, r2):      # ends at distances r1, r2 from the face
        p = np.sqrt((xs[:, None] - u) ** 2 + r1 ** 2); q = np.sqrt((xs[:, None] - u) ** 2 + r2 ** 2); t = np.clip((6 - np.abs(xs[:, None] - u)) / 3, 0, 1); return np.stack([(rho * t * np.exp(-1j * kk * (p + q))).sum(1) * .01 * np.sqrt(kk * (r1 + r2) / r1 / r2 / 2 / np.pi) * np.exp(1j * np.pi / 4) * CC / (r1 + r2) for kk in k], 1)
    def picture(H, base): R = (H * np.exp(2j * k * base)).reshape(len(x), 4, -1).transpose(0, 2, 1); return pic(R * w, d, F)[None] * SC
    O = np.repeat((CC / 2 / a * o * np.exp(-2j * k * a))[None], len(x), 0); So = picture(O + o * 2 * BACK * echo(x, N - a, N + a) + o ** 2 * echo(x, N + a, N + a), a); return So, picture(echo(x + along, N - a - dist, N - a - dist), N - a)
if __name__ == "__main__":
    f = np.array([1.6, 2.4, 3.2, 4.0, 4.8]) * 1e9; F = tones(f)
    if sys.argv[1] == "test":
        x, d, a, N = np.arange(3.5, 7.51, .1), np.arange(-.3, 11.4, .03), 2.24, 5.65; m = (x >= 4.79) & (x <= 6.11)
        for nm, kw in (("exact walk", {}), *((f"{1000 * t:.0f} mm off in distance", dict(dist=t)) for t in (.002, .005, .01)), ("2 cm off along the wall", dict(along=.02))):
            So, St = made(x, d, F, a, N, **kw); ref = np.median(level(So, d, 0, 0)); A, B = predict(So, St, x, d, F, a, N); s = f"{nm:26s}"
            for D, P in ((N - a, A), (N, B)): b = np.median(level(So, d, D, ref)[m]); s += f" | {D:.2f} m: {b:5.1f} dB, less by {b - np.median(level(So - P, d, D, ref)[m]):5.1f}, with one fitted number {b - np.median(level(So - fit(So, P, d, D), d, D, ref)[m]):5.1f}"
            print(s)
    else:
        os.environ.setdefault("SIDE", sys.argv[1]); import villa as V; from scan_small import profile
        s, v = sys.argv[1], os.environ["VILLA"]; q = np.load(f"results/oneside/around/profile/{v}_{s}.npz"); t = np.load(sys.argv[2]); assert int(t["turned"]) == 1; a, N = float(q["dist"]), V.OUT["neighbours"][s]["d"]; L, dp = (15., V.OUT["depth"]) if s in ("back", "front") else (V.OUT["depth"], 15.); H = t["H"]; H = H.reshape(len(t["tx"]), -1, H.shape[-1])[:, 0]; tx, rx = t["tx"], t["rx"]
        xt, dt, Z, St = profile(H, tx, rx, t["freqs"], N - a, L, dp); zz = np.round(np.c_[np.minimum(tx[:, 2], rx[:, 2]), np.maximum(tx[:, 2], rx[:, 2])], 2); hat = np.clip(1 - np.abs((tx[:, 0] + rx[:, 0])[None] / 2 - xt[:, None]) / .1, 0, None); n = np.array([hat[:, (zz == z).all(1)].sum(1) for z in Z]); lo = q["z"].max(1) < 2.5; assert np.allclose(q["z"][lo], Z) and np.allclose(q["x"], xt)
        c = np.flatnonzero((n > .8 * np.median(n[n > 0])).all(0)); c = np.arange(c[0], c[-1] + 1); x = xt[c]; St = St[:, c].astype(complex) / n[:, c, None, None]; Sf = q["S"][lo].astype(complex) / q["n"][lo][:, :, None, None]; So = Sf[:, c]; d = q["d"]; print(f"{v} {s}: turned walk from {x[0]:.1f} to {x[-1]:.1f} m, neighbour {N - a:.2f} m away, antennas {a} m from the own wall")
        T = spec(St[..., (d > GATE[0]) & (d < GATE[1]), :], d[(d > GATE[0]) & (d < GATE[1])], F) / win(F) / SC * 2 * (N - a) / CC; print("neighbour's own strength, dB, by place (window about 0, block about -11):", " ".join(f"{u:.1f}:{20 * np.log10(np.median(np.abs(T[:, i]))):.0f}" for i, u in enumerate(x) if i % 3 == 0))
        A, B = predict(So, St, x, d, F, a, N); ref = np.median(level(Sf, d, 0, 0)[(q["x"] > .6) & (q["x"] < L - .6)]); m = (x >= 4.79) & (x <= 6.11); Y = {}; Q = Sf.copy()
        for D in (N - a, N, 2 * N - a):
            if D < d[-1] - .5: Q = Q - subtract(Q * q["n"][lo][:, :, None, None], q["x"], d, f, D, 1, 0, (0,)) / q["n"][lo][:, :, None, None]
        Fi = fit(So, A, d, N - a) + fit(So, B, d, N); Y = {"as scanned": So, "today's removal": Q[:, c], "turned, no fitted number": So - A - B, "turned, one number each": So - Fi}
        for nm, y in Y.items(): print(f"  {nm:26s}" + "".join(f" | {D:.2f} m: middle {np.median(level(y, d, D, ref)[m]):6.1f}, 90 % {np.percentile(level(y, d, D, ref)[m], 90):6.1f}" for D in (N - a, N)) + f" | other depths 1.5 to 9 m, middle {np.median([np.median(level(y, d, D, ref)[m]) for D in np.arange(1.5, 9, .1) if min(abs(D - N), abs(D - N + a)) > .4]):6.1f}")
        for D in (N - a, N):                 # made-up wall, 40 dB under the outer wall, along all places or 1.5 m
            O = spec(So[..., np.abs(d) < .3, :], d[np.abs(d) < .3], F); O = np.median(O.real, 1) + 1j * np.median(O.imag, 1)
            for nm, on in (("all along", np.ones(len(x))), ("3 m long", ((x > 4.5) & (x < 7.5)) * 1.)):
                E = pic(O[:, None] * on[None, :, None, None] * .01 * np.exp(-4j * np.pi * F * D / C0), d, F); lev = lambda y: np.median(level(y, d, D, ref)[m & (on > 0)]); ghost = lambda y: np.median(level(y, d, 2 * N - a - D, ref)[m & (on > 0)]) - lev(E); A2, B2 = predict(So + E, St, x, d, F, a, N); no = So + E - A2 - B2 - Y["turned, no fitted number"]; F2 = So + E - fit(So + E, A2, d, N - a) - fit(So + E, B2, d, N) - Y["turned, one number each"]; print(f"  made-up wall {nm} at {D:.2f} m loses {lev(E) - lev(no):.1f} dB without, {lev(E) - lev(F2):.1f} dB with a fitted number; false wall at {2 * N - a - D:.2f} m, against the made-up one: {ghost(no):.0f} dB without, {ghost(F2):.0f} dB with")
        for nm, dz, al in (("2 mm", .002, 0), ("5 mm", .005, 0), ("10 mm", .01, 0), ("2 cm along", 0, .02)):      # second walk off, both ways
            o = []
            for sg in (1, -1):
                g = St if not dz else pic(spec(St, d, F) * np.exp(-4j * np.pi * F * sg * dz / C0), d, F); g = g if not al else np.stack([np.apply_along_axis(lambda y: np.interp(x + sg * al, x, y.real) + 1j * np.interp(x + sg * al, x, y.imag), 0, g[i]) for i in range(len(g))]); A2, B2 = predict(So, g, x, d, F, a, N); o.append([np.median(level(y, d, D, ref)[m]) for y in (So - A2 - B2, So - fit(So, A2, d, N - a) - fit(So, B2, d, N)) for D in (N - a, N)])
            print(f"  second walk off by {nm:10s}: rest without fit {np.max(o, 0)[0]:.1f}, {np.max(o, 0)[1]:.1f}; with {np.max(o, 0)[2]:.1f}, {np.max(o, 0)[3]:.1f} dB (worse of the two directions)")
