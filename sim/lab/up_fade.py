"""height_fade.py one floor up: how strong are the copies of the neighbour house and the real upper walls at each antenna height? Do the garden wall's copies fade when the antennas rise above the garden wall, while real walls stay? Depth profile of a few antenna pairs per height, relative to the outer wall. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAYS=1500000 python sim/lab/up_fade.py <x,x,x> <z,z,z>"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, around as A
side = os.environ["SIDE"]; xs, zs = ([float(q) for q in sys.argv[k].split(",")] for k in (1, 2)); os.environ["VILLA"] += f"_upfade_{side}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); g = V.GAPS[side]
d = np.arange(-1, 10, .01); win = np.hanning(len(W.FREQS)); P = {}
for z in zs:
    p = []
    for x in xs:
        for o in (-.05, 0., .05):                              # three neighbours, so that one bad phase does not decide
            t, r = A.to_house(side, [(x + o, -A.DIST, z)]), A.to_house(side, [(x + o + .025, -A.DIST, z + .1)])
            h, _ = W.run_window(xml, objs, [(*q, "p") for q in t], [(*q, "p") for q in r], 8, int(os.environ.get("RAYS", 1500000))); h = h.reshape(-1) * win; a = np.abs(np.exp(4j * np.pi * np.outer(d + A.DIST, W.FREQS) / W.C0) @ h); p.append(20 * np.log10(a) - 20 * np.log10(a[np.abs(d) < .3].max()))
    P[z] = np.array(p)
np.savez(os.path.join(W.ROOT, f"results/oneside/around/stand/upfade_{side}.npz"), d=d, z=np.array(zs), x=np.array(xs), P=np.array([P[z] for z in zs]), dist=A.DIST, gap=g)
n = V.OUT["neighbours"].get(side); marks = {} if not n else {f"NEIGHBOUR {t}": n["d"] - k * A.DIST - .09 for k, t in enumerate(("d", "d - a", "d - 2a"))}; walls = [w for w in V.WALLS if w["axis"] == ("x" if side in ("back", "front") else "y") and w["z"][0] > 1]
for w in walls: marks[w["name"]] = {"back": 0, "front": 0, "west": 0, "east": 0}[side] + (abs(w["at"] - (V.WALLS[0]["at"] if side == "front" else 0)) if side in ("front", "west") else (max(q["at"] for q in V.WALLS if q["axis"] == w["axis"]) - w["at"]))
print(side, "garden wall", V.OUT.get("bnd_h", V.OUT) if V.OUT else "", "distance", A.DIST, "gap", g)
for n, m in sorted(marks.items(), key=lambda q: q[1]):
    if .5 < m < 9: print(f"{n:24s} {m:5.2f} m: " + "  ".join(f"z {z:.2f}: {np.median(P[z][:, np.abs(d - m) < .15].max(1)):6.1f} dB" for z in zs))
