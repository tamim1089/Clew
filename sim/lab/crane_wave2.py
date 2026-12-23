"""Crane, wave 2: stored 20 m scans (antennas over the garden wall, "_over") of seen houses G501 to G505, frozen rule crane_far_v4.
1) do drawn lines sit on furniture faces more often than 0.6 m to either side? 2) walls closer than 1.7 m in depth: both shown? Simulated; truth only scores."""
import os, sys, io, glob, contextlib, importlib, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("HARD", "1")
import crane_far_v4 as F, villa
tot = {}; pair = [0, 0, 0]; lanes = 0
for f in sorted(glob.glob("results/neon/raw_hollow_G50[1-5]_*_far20_pole_back10_over.npz")):
    with contextlib.redirect_stdout(io.StringIO()): q, M = F.V.face(f)
    os.environ["VILLA"] = q["h"]; importlib.reload(villa)
    got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    W = [w for w in q["W"] if w["z"][0] < 3]
    for k, x in enumerate(q["u"]):
        walls = sorted(w["at"] for w in W if w["a"] < x < w["b"]); near = lambda z, t: any(abs(z - y) <= t for y in walls)
        solid = sorted(w["at"] for w in W if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"]))
        for a, b in zip(solid, solid[1:]):
            if .15 < b - a < 1.7:
                h = [any(abs(z - p) <= .2 for p in got.get(k, [])) for z in (a, b)]; pair[0] += 1; pair[1] += all(h); pair[2] += any(h)
        for it in villa.FURNITURE:
            x0, x1, y0, y1, z0, z1 = it["box"]
            if not (x0 < x < x1) or z0 > 2.5: continue
            c = "stair boxes" if "stair" in it["name"] else it["cls"]
            r = tot.setdefault(c, [0, 0, 0, 0])
            for n, sh in ((0, 0.), (2, -.6), (2, .6)):
                faces = [y0 + sh, y1 + sh]
                if any(near(z, .3) for z in faces): continue
                r[n] += any(abs(p - z) <= .15 for p in got.get(k, []) for z in faces); r[n + 1] += 1
    print(os.path.basename(f), q["h"], len(M), "lines", flush=True)
for c, (a, n, b, m) in sorted(tot.items()): print(f"{c}: a line on its face in {a}/{n} = {a / max(n, 1):.2f} of places; 0.6 m aside {b}/{m} = {b / max(m, 1):.2f}")
print(f"two walls 0.15 to 1.7 m apart: {pair[0]} places, both shown {pair[1] / max(pair[0], 1):.2f}, at least one {pair[2] / max(pair[0], 1):.2f}")
