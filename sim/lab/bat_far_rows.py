"""Bat: my ticked rows redone for radios 20 m outside the garden wall (22.1 m from the house face). Calculated; no far trace used. Usage: python bat_far_rows.py"""
import io, os, sys, contextlib, numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.dirname(here)]
S = open(f"{here}/bat_batch2.py").read(); S = S[:S.index("print(f\"{len(H)} houses")]; exec(S)      # house files and helpers as in batch2
exec("def walls_of" + open(f"{here}/bat_batch2.py").read().split("def walls_of", 1)[1].split("for v in [f\"G{i}\"")[0])
F0 = 22.1; lam = .094
def places(L, D, off): return [(q, -off) for q in np.linspace(1.2, L - 1.2, 9)] + [(q, D + off) for q in np.linspace(1.2, L - 1.2, 9)] + [(x, q) for x in (-off, L + off) for q in np.linspace(1.2, D - 1.2, 7)]
for v in [f"G{i}" for i in range(501, 506)]:
    inner, L, D = walls_of(v); pl = places(L, D, F0); N = np.array([[sum(crosses(np.array([x, y]), np.array(a), w) for w in inner) for a in pl] for x in np.arange(.5, L - .4, .5) for y in np.arange(.5, D - .4, .5)])
    n0 = (N == 0).sum(1); one = (N[:, :9] == 0).sum(1)
    print(f"{v} from 22 m, four sides: clear places of 32, middle {np.median(n0):.0f}, 1 in 10 at most {np.quantile(n0, .1):.0f}; spots needing 2+ inner walls from every place {100 * np.mean(N.min(1) >= 2):.0f} %; front side only: no clear place {100 * np.mean(one == 0):.0f} %, needs 2+ {100 * np.mean(N[:, :9].min(1) >= 2):.0f} %")
def blocked(box, P, A):
    x0, x1, y0, y1 = box; s = np.linspace(0, 1, 2000)[:, None]; X = P + s * (np.array(A) - P); return ((X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1)).any()
for name, w, d, g in (("fridge 0.7 x 0.7", .7, .7, .3), ("metal shield 1.2 x 0.05", 1.2, .05, .3), ("car 4.5 x 1.8", 4.5, 1.8, .3)):
    r = np.random.default_rng(1); clear = []
    for _ in range(600):
        P = np.array([r.uniform(1.5, 13.5), r.uniform(1.5, 10.5)]); o = r.integers(4); u = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)][o]); cen = P + u * (g + d / 2); hw, hd = (d / 2, w / 2) if o < 2 else (w / 2, d / 2)
        clear.append(sum(not blocked((cen[0] - hw, cen[0] + hw, cen[1] - hd, cen[1] + hd), P, a) for a in places(15., 12., F0)))
    clear = np.array(clear); db = lambda n: -10 * np.log10(max(n, .5) / 32)
    print(f"{name} m, person {g} m behind, from 22 m: clear places middle {np.median(clear):.0f} (loss {db(np.median(clear)):.1f} dB), 1 in 10 at most {np.quantile(clear, .1):.0f}, least {clear.min()}; no clear place {100 * np.mean(clear == 0):.0f} %")
spread = lambda a, b: 40 * np.log10(b / a)
print(f"person 0.5 m inside against 5 m inside, distance only: from 22 m {spread(F0 + .5, F0 + 5):.1f} dB; from 1 m {spread(1.5, 6):.1f} dB")
print(f"two people 0.5 m apart in depth, level ratio from distance: {spread(F0 + 4.75, F0 + 5.25):.2f} dB at 22 m, {spread(5.75, 6.25):.2f} dB from 1 m")
for a, what in ((20., "walked 20 m"), (.85, "standing, antennas spread 0.85 m"), (.15, "standing, one 15 cm panel")):
    print(f"sideways cell at 27 m, 3.2 GHz, {what}: {lam * 27 / (2 * a):.2f} m")
print(f"looking down on a body 0.6 m high at 27 m from 2.8 / 6 m: {np.degrees(np.arctan(2.2 / 27)):.0f} / {np.degrees(np.arctan(5.4 / 27)):.0f} degrees")
with contextlib.redirect_stdout(io.StringIO()):
    import things_physics as T
for name, g, wd, z0, z1 in (("washer", "metal", .6, 0., .85), ("wardrobe", "chipboard", 1.6, 0., 2.2)):
    for r in (2.0, F0 + 3):
        out = []
        for h in (1.2, 2.3, 2.8, 4.5, 6.0):
            p = [T.peak(T.echo(T.R[g], -wd / 2, wd / 2, 0., z0, z1, h, r, floor=fl)) for fl in (True, False)]; out.append(f"{h} m {20 * np.log10(abs(p[0]) / abs(p[1])) if np.ndim(p[0]) == 0 else p[0] - p[1]:+.1f}")
        print(f"floor corner adds to {name} at {r:.0f} m, dB: " + "; ".join(out))
