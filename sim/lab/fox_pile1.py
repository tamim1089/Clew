"""Fox: rows settled with sums and files already here. CALCULATED unless it says simulated (G502 scans). Prints "ID ..." lines.
Run: fox_pile1.py [count|sums|svd]"""
import os, sys, numpy as np
os.environ.update(HARD="1", VILLA="G502", SIDE="front"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V
C = 299792458.0; L = lambda x: 10 * np.log10(x); part = sys.argv[1]
if part == "count":
    g = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < 1]; u = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] > 3]
    d = sum(len(w["doors"]) for w in g); du = sum(len(w["doors"]) for w in u); out = sum(map(len, V.OUT["doors"].values()))
    fur = [f for f in V.FURNITURE if f["cls"] not in ("door", "gate", "duct")]; fg = [f for f in fur if f["box"][4] < 3.4]
    ducts = sum(f["cls"] == "duct" for f in V.FURNITURE); bodies = V.PEOPLE
    print(f"P1.5.1 outline: 4 numbers for a rectangle, G502 {V.OUT.get('width')} by {V.OUT['depth']} m")
    print(f"P1.5.2/3/4/5/6 inner wall pieces: ground {len(g)}, upper {len(u)}; positions {len(g)}+{len(u)}, ends {2 * len(g)}+{2 * len(u)}, thicknesses and materials {len(g)}+{len(u)} each")
    print(f"P1.5.7/8 doorways: ground {d}, upper {du}, outer doors {out}; 2 numbers (middle, width) and 1 state each")
    st = V.STAIRS; print(f"P1.5.9 stairs: {type(st).__name__} {st}"[:300])
    print(f"P1.5.10/11 floor height 3.5 m: 1 number; slab {V.SLAB_T} m: 1 number")
    print(f"P1.5.12/13/14/15 furniture and appliances: {len(fur)} pieces ({len(fg)} ground, {len(fur) - len(fg)} upper, ducts {ducts} not counted); place+turn {3 * len(fur)}, sizes {3 * len(fur)}, materials {len(fur)}; kinds {sorted({f['mat'] for f in fur})}")
    print(f"P1.5.16/17 bodies: {len(bodies)} ({[p.get('name') if isinstance(p, dict) else p for p in bodies]}); 4 numbers each (x, y, floor, pose)")
if part == "sums":
    F = np.linspace(1.6e9, 4.8e9, 401); E0 = 8.8541878128e-12
    def eps(m, f=F):
        if m in V.CUSTOM: e, s = V.CUSTOM[m][0] + 0 * f, V.CUSTOM[m][1] + 0 * f
        else:
            a, b, c, d = {"gypsum": (2.73, 0, .0085, .9395), "tile": (1.48, 0, .0011, 1.0750), "concrete": (5.24, 0, .0462, .7822), "chipboard": (2.58, 0, .0217, .78)}[m]; e, s = a * (f / 1e9) ** b, c * (f / 1e9) ** d
        return e - 1j * s / (2 * np.pi * f * E0)
    def slab(m, d, graze, pol, f=F):
        e = eps(m, f); s, c = np.sin(graze), np.cos(graze); q = np.sqrt(e - c * c)
        r = (s - q) / (s + q) if pol == "H" else (e * s - q) / (e * s + q); ph = np.exp(-2j * np.pi * f / C * d * q); den = 1 - r * r * ph * ph
        return r * (1 - ph * ph) / den, (1 - r * r) * ph / den
    for h in (2.3, 2.8):
        t = np.arctan((3.5 - h) / 27)
        for pol in "HV":
            a, b = (L(np.mean(np.abs(slab(m, d, t, pol)[0]) ** 2)) for m, d in (("gypsum", .0125), ("tile", .015)))
            print(f"P1.1.4 antenna {h} m, ray meets the ceiling at {np.degrees(t):.1f} deg, {pol}: gypsum reflects {a:.1f} dB, tile {b:.1f} dB, difference {a - b:.1f} dB")
    er = 5.24
    def fres(graze, pol):
        s, c = np.sin(graze), np.cos(graze); q = np.sqrt(er - c * c); return ((s - q) / (s + q) if pol == "H" else (er * s - q) / (er * s + q)) ** 2
    for deg in (2, 5, 10, 20):
        t = np.radians(deg); print(f"P1.1.5 two block walls at right angles, {deg} deg off square: " + " ".join(f"{ant} antenna {L(fres(t, p) * fres(np.pi / 2 - t, p) / fres(np.pi / 2, p)):.1f} dB" for p, ant in (("H", "vertical"), ("V", "horizontal"))) + " against one wall face seen square on (same area)")  # vertical walls: the plane of incidence is level, so s-polarisation is the vertical antenna
    f = np.arange(1.6e9, 4.81e9, 8e6); win = np.hanning(len(f)); dep = np.arange(0, .30, .001)
    for sep in np.arange(.02, .16, .005):
        out = []
        for phase in (0, np.pi):
            z = np.abs(np.exp(1j * 4 * np.pi * np.outer(dep - .15, f) / C) @ (win * (np.exp(-1j * 4 * np.pi * f * (-sep / 2) / C) + np.exp(1j * phase) * np.exp(-1j * 4 * np.pi * f * (sep / 2) / C))))
            pk = [i for i in range(1, len(z) - 1) if z[i] > z[i - 1] and z[i] >= z[i + 1] and z[i] > .5 * z.max()]
            out.append(len(pk) >= 2 and min(z[pk[0]:pk[-1] + 1]) < .708 * min(z[pk[0]], z[pk[-1]]))
        if all(out): print(f"P1.2.17 two equal flat faces show as two peaks (3 dB dip, in phase or opposed, Hann window 1.6-4.8 GHz) from {sep * 100:.1f} cm apart in path, {sep * 100 / np.sqrt(er):.1f} cm of block"); break
    for t_w in (.2, .1):
        for walls in (1, 3):
            th = np.linspace(-np.radians(20), np.radians(20), 201); extra = walls * t_w * (np.sqrt(er - np.sin(th) ** 2) - np.cos(th) - (np.sqrt(er) - 1))
            loss = [-20 * np.log10(abs(np.mean(np.exp(-1j * 4 * np.pi * fr / C * extra)))) for fr in (1.6e9, 3.2e9, 4.8e9)]
            print(f"P1.6.13 {walls} walls of {t_w * 100:.0f} cm uncorrected over a +-20 deg walk: extra path varies {200 * (extra.max() - extra.min()):.1f} cm there and back; focusing loses {loss[0]:.1f} / {loss[1]:.1f} / {loss[2]:.1f} dB at 1.6 / 3.2 / 4.8 GHz")
    lam = C / 3.2e9
    for h in (2.8, 10.0):
        th = np.arctan(h / 27.1)
        for name, fh, free in (("counter 0.9 m", .9, 3.0), ("full wall 3 m", 3.0, 3.0)):
            strip = min(fh * np.cos(th), free * np.sin(th)); print(f"P1.2.12 antenna {h} m: floor corner of a {name}: lit strip {strip:.2f} m, level against the full wall {20 * np.log10(strip / min(3.0 * np.cos(th), 3.0 * np.sin(th))):.1f} dB; a mirror echo from the face needs the antenna below {fh} m")
    for name, fill in (("boards only", [("chipboard", .02), ("chipboard", .02)]),):
        T = 1
        for m, d in fill: T = T * slab(m, d, np.pi / 2, "H")[1]
        two = -40 * np.log10(np.abs(T))
        print(f"P1.3.15 wardrobe {name}: loses {np.mean(two):.1f} dB there and back on average (1.6-2.4 GHz {np.mean(two[F < 2.4e9]):.1f}, 4.0-4.8 GHz {np.mean(two[F > 4e9]):.1f}); contents not modelled")
    for h in (2.5, 10.0):
        t = np.arctan((h + 1.5) / 27.1); late = 2 * h * 1.5 / 27.1
        gr = lambda pol: L(np.mean(np.abs(slab("concrete", 1.0, t, pol)[0]) ** 2))
        print(f"P1.4.5 antenna {h} m, target 1.5 m: one ground bounce on concrete at {np.degrees(t):.0f} deg is {gr('H'):.0f} dB (H) or {gr('V'):.0f} dB (V) under the straight path, {late:.2f} m later")
    for h in (2.3, 10.0):
        print(f"P1.4.9 antenna {h} m: parapet top (7.5 m, 22.1 m out) lands {np.hypot(22.1, 7.5 - h) - np.hypot(22.1, 0):.2f} m behind the facade depth; mirror echo from the parapet face needs the antenna between 7.0 and 7.5 m")
if part == "svd":
    for s in ("front", "west"):
        q = np.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); H = q["H_hollow"]; m, n = H.shape
        sv = np.linalg.svd(H, compute_uv=False); ns = 10 ** ((-134 + 30 - 8) / 20); edge = ns * (np.sqrt(m) + np.sqrt(n))
        k = int((sv > edge).sum()); bits = float(np.log2(1 + (sv[sv > edge] / ns) ** 2).sum()); senders = len(np.unique(np.round(q["tx"], 2), axis=0)); sec = senders * n * 1e-3
        print(f"P1.6.9 {s}: {m} sender-receiver pairs x {n} tones; singular values above 1 microwatt noise (1 kHz a tone): {k} of {min(m, n)}; above 10x and 100x that edge: {int((sv > 10 * edge).sum())}, {int((sv > 100 * edge).sum())}")
        print(f"P1.6.11 {s}: {bits:.0f} bits over {senders} sender places x {n} tones x 1 ms = {sec:.0f} s, {bits / sec:.0f} bits a second")
