"""Seal: echoes by way of the garden's end walls, G502, west and east walk 1.0 m from the house. Geometry by mirror images, strengths from the drawn walls.
Run: seal_corners.py          (geometry and strength)   |   seal_corners.py scan   (yard minus no-yard in the saved traces)"""
import os, sys, numpy as np
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V
C0 = 299792458.0
O = V.OUT; D, gap, a = O["depth"], O["gap"], 1.0
ENDS = dict(front=-gap["front"], back=D + gap["back"])          # end walls of both side gardens, world y
XS = np.arange(-0.5, 11.91, 0.1)                                # walking positions (world y), as in the saved scans

def paths(g, x):
    """(name, length, list of end angles off boresight in degrees, walls with incidence angle, number of equal paths, ok)"""
    out = [("plain", 2 * g + 2 * a, (0, 0), [("H", 0), ("G", 0), ("H", 0)], 1, True)]
    for end, Y in ENDS.items():
        d = abs(Y - x); s = np.sign(Y - x)
        th = np.degrees(np.arctan2(d, g + a)); y1 = x + s * d * a / (g + a)        # A: house, garden, end, house
        out.append((f"A {end}", 2 * np.hypot(g + a, d), (th, th), [("H", th), ("G", th), ("E", 90 - th), ("H", th)], 1, 0 <= y1 <= D))
        if g > a:                                                                 # B: house, end, garden, straight back (and reversed)
            ph = np.degrees(np.arctan2(d, g)); y1 = x + s * d * a / g
            out.append((f"B {end}", 2 * np.hypot(g, d), (ph, 180 - ph), [("H", ph), ("E", 90 - ph), ("G", ph)], 2, 0 <= y1 <= D))
        ch = np.degrees(np.arctan2(d, g - a))                                      # C: corner only, behind the walker
        out.append((f"C {end}", 2 * np.hypot(g - a, d), (180 - ch, 180 - ch), [("G", ch), ("E", 90 - ch)], 1, True))
        out.append((f"D {end}", 2 * d, (90, 90), [("E", 0)], 1, d > 0))           # D: straight to the end wall
    return out

def cut(phi): return min(12 * (phi / 65) ** 2, 40.0)            # the scan's antenna, one end, dB

def scan():
    for side in ("west", "east"):
        g = gap[side]; z = {k: np.load(f"results/neon/raw_hollow_G502_{side}_d100_{k}_fb40.npz") for k in ("none", "noext")}
        tx, rx, f = z["none"]["tx"], z["none"]["rx"], z["none"]["freqs"]
        assert np.allclose(tx, z["noext"]["tx"]) and np.allclose(rx, z["noext"]["rx"])
        H = {"diff": z["none"]["H_hollow"] - z["noext"]["H_hollow"], "none": z["none"]["H_hollow"]}
        n = 8192; w = np.hanning(len(f)); dL = C0 / (n * (f[1] - f[0])); L = np.arange(n) * dL
        P = {k: np.abs(np.fft.ifft(v * w, n=n, axis=1)) * n / w.sum() for k, v in H.items()}
        near = (np.abs(rx[:, 0] - tx[:, 0]) < 0.2) & (np.abs(tx[:, 2] - 2.0) < .01) & (np.abs(rx[:, 2] - 2.0) < .01)
        xm = 0.5 * (tx[:, 0] + rx[:, 0])
        def level(k, m, Lc, half=0.12):                        # power mean over pairs of the strongest value near each pair's own path length
            return 10 * np.log10(np.mean([P[k][i][np.abs(L - l) < half].max() ** 2 for i, l in zip(np.flatnonzero(m), np.broadcast_to(Lc, m.sum()))]) + 1e-30)
        outer = level("none", near, 2 * a, 0.3); Lp = 2 * g + 2 * a
        print(f"{side}: outer wall echo {outer:.1f} dB; plain garden copy {level('diff', near, Lp) - outer:+.1f} dB against it at {Lp:.2f} m path (middle of the walk, all positions)")
        nb = 2 * O["neighbours"][side]["d"] + 2 * a
        fixed = lambda Lc: ((Lc > Lp - .3) & (Lc < Lp + 1.35)) | ((Lc > nb - .3) & (Lc < nb + 1.1))      # lengths where the garden and neighbour copies sit at every position
        seen = {}
        for x0 in np.arange(0.0, 11.5, 1.0):
            m = near & (xm >= x0 - .5) & (xm < x0 + .5)
            if not m.any(): continue
            p = level("diff", m, Lp); row = [f"x {x0:4.1f}:"]
            for end, Y in ENDS.items():
                Lc = 2 * np.hypot(g + a, np.abs(Y - xm[m]))
                mm = m.copy(); mm[m] = ~fixed(Lc); Lc = Lc[~fixed(Lc)]
                if not len(Lc) or not 1 <= np.median(Lc) / 2 - a <= 8: continue
                bg = np.median([level("diff", mm, Lc + o) for o in (-1.0, -0.75, -0.5, 0.5, 0.75, 1.0)])
                row.append(f"{end} echo at depth {np.median(Lc) / 2 - a:.1f} m: {level('diff', mm, Lc) - p:+4.0f} dB against plain (around it {bg - p:+4.0f}, {len(Lc)} pairs)")
            print("  " + " | ".join(row))

def model():
    import block_shape as B, hollow
    FQ = np.linspace(1.6e9, 4.8e9, 81); W2 = np.hanning(83)[1:-1] ** 2
    lay = {k: hollow.draw(k2, "G502", float(V.HARD_INFO["damp_db"])) for k, k2 in (("H", "out"), ("G", "bnd"), ("E", "bnd"))}
    cache = {}
    def R2(w, ang):                                             # power reflected, band mean, at this angle (5 degree steps)
        ang = min(85, 5 * round(ang / 5)); key = ("G" if w == "E" else w, ang)
        if key not in cache:
            L, p = lay[w]; v = np.array([B.layers([(t, [(sh, e(q)) for sh, e in cc]) for t, cc in L], q, p["period"], float(ang), N=5)[0] for q in FQ])
            cache[key] = 10 * np.log10((W2 * np.abs(v) ** 2).sum() / W2.sum())
        return cache[key]
    for side in ("west", "east"):
        g = gap[side]; res = {}
        for x in XS:
            ref = None
            for name, L, ends, walls, n, ok in paths(g, x):
                lev = -20 * np.log10(L) - cut(ends[0]) - cut(ends[1]) + sum(R2(w, t) for w, t in walls) + 20 * np.log10(n)
                if name == "plain": ref, Lp = lev, L; continue
                res.setdefault(name, []).append((x, L / 2 - a, lev - ref, ok))
        print(f"{side}: garden gap {g} m, plain copy at depth {g:.2f} m; walk {XS[0]:.1f} to {XS[-1]:.1f} m")
        for name, r in res.items():
            x, dep, rel, ok = map(np.array, zip(*r)); m = ok.astype(bool) & (dep >= 1) & (dep <= 8)
            if not m.any(): print(f"  {name}: never inside 1 to 8 m"); continue
            def part(s): return f"{rel[m & s].max():+.0f}" if (m & s).any() else "none"
            loud = m & (rel > -15)
            print(f"  {name}: inside 1 to 8 m for {m.sum() * .1:.1f} m of walk (x {x[m].min():.1f} to {x[m].max():.1f}), depth {dep[m].min():.1f} to {dep[m].max():.1f}; strongest {part(x > -9)} dB, "
                  f"without last 2 m {part(x <= 9.9)}, without 2 m at both ends {part((x >= 1.5) & (x <= 9.9))}; over -15 dB for {loud.sum() * .1:.1f} m" + (f" (x {x[loud].min():.1f} to {x[loud].max():.1f})" if loud.any() else ""))
            if name[0] == "A":
                print("     x: depth, dB  " + "; ".join(f"{x[i]:.1f}: {dep[i]:.1f}, {rel[i]:+.0f}" for i in range(0, len(x), 15) if ok[i]))

scan() if sys.argv[1:] == ["scan"] else model()
