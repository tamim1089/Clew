"""What should a scan of G502's upper floor hear? Image-method model (upstairs_image.py), CALCULATED.
One run per side and row pair, saved to docs/debate/agents/upstairs/. Profiles by depth for: everything, outside only
(no inner wall in the path), and each upper wall's own paths.
Usage: python upstairs_predict.py <side> <z1> <z2> [a=1.0] [pol=VV] [fb=40]"""
import os, sys, time
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
import numpy as np, upstairs_image as U, villa as V

side, z1, z2 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
a = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
pol = sys.argv[5] if len(sys.argv) > 5 else "VV"
fb = float(sys.argv[6]) if len(sys.argv) > 6 else 40.0
ds = float(os.environ.get("DS", "0.25"))
T = time.time()
S = U.scene()
seqs = U.sequences(S, side)
house, length, D = U.side_frame(side)
k = dict(west=0, east=0, front=1, back=1)[side]
walls = [w for w in V.WALLS if w["name"].startswith("f_") and w["axis"] == ("y" if k == 0 else "x")]
inner = {w["name"] for w in V.WALLS if w["name"] not in ("facade", "back", "west", "east")}
behind = {s.name for s in S if s.tag in ("neighbour", "garden", "street", "car", "unit")}
d = np.arange(0.2, min(D if side in ("west", "east") else D, 12.0), 0.025)
L = 2 * (a + d)
xs = np.arange(0.6, length - 0.6 + 1e-9, ds)
pairs = [(z1, z1), (z2, z2), (z1, z2)]
cats = ["all", "out"] + [w["name"] for w in walls]
P = {c: np.zeros((len(xs), len(d))) for c in cats}
ref = []
outer = next(s for s in S if s.name == dict(front="facade").get(side, side))
for i, s in enumerate(xs):
    for za, zb in pairs:
        acc = {c: np.zeros(len(d), complex) for c in cats}
        for off in (-0.05, 0.05):
            t = house(s - off, a, za); r = house(s + off, a, zb)
            H, got = U.echoes(t, r, side, S, seqs, pol, fb=fb)
            sums = {c: np.zeros(len(U.F), complex) for c in cats}
            for names, ln, h in got:
                sums["all"] += h
                nin = [n for n in names if n in inner]
                if not nin:
                    sums["out"] += h
                elif len(set(nin)) == 1 and nin[0] in sums and not (set(names) & behind):
                    sums[nin[0]] += h
            for c in cats:
                if np.any(sums[c]):
                    acc[c] += U.range_profile(sums[c], L)
        for c in cats:
            P[c][i] += np.abs(acc[c] / 2) ** 2 / len(pairs)
    # the outer wall's own echo here, straight on (reference for dB)
    t = house(s - 0.05, a, z1); r = house(s + 0.05, a, z1)
    H, _ = U.echoes(t, r, side, S, [(outer,)], pol, fb=fb)
    u = s; zz = z1
    if outer.material(u, zz) == "out":
        ref.append(abs(U.range_profile(H, np.array([2 * a]))[0]))
ref = float(np.median(ref)) if ref else 1.0
tag = f"{side}_{z1:g}_{z2:g}_a{a:g}_{pol}_fb{fb:g}"
out = os.path.join(V.ROOT, "docs", "debate", "agents", "upstairs", f"pred_{tag}.npz")
np.savez_compressed(out, x=xs, d=d, ref=ref, a=a, **{c: (10 * np.log10(P[c] / ref ** 2 + 1e-30) + 20 * np.log10(a + d)[None]).astype(np.float32) for c in cats})
print(f"{tag}: {len(xs)} places, outer wall reference {20 * np.log10(ref):.0f} dB, {time.time() - T:.0f} s -> {out}", flush=True)
