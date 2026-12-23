"""Otter, run of 23 Dec: three tests on the aimed G502 pole scans from 20 m. Simulated. Truth only picks the places.
  P2.1.2 copy level per antenna height; P2.5.5 high band minus low band, walls against garden copy; P2.5.19 width of the peak in depth.
  python sim/lab/otter_now.py west|front"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
side = sys.argv[1]; os.environ.update(HARD="1", VILLA="G502", SIDE=side)
import numpy as np, crane_far_c as F
S = F.S; TMP = "/tmp/claude-1000/s/314614984985/scratchpad"
src = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; q = dict(np.load(src)); fr = q["freqs"]; h = q["tx"][:, 2]
def maps(name, rows=slice(None), tones=slice(None)):
    p = f"{TMP}/otter_now_{side}_{name}.npz"
    d = dict(q, H_hollow=q["H_hollow"][rows][:, tones].astype(np.complex64), tx=q["tx"][rows], rx=q["rx"][rows], freqs=fr[tones])
    np.savez(p, **d); u, v, deep, flip, A0, A, z0, g = S.one(p, "G502", side)
    os.remove(p); os.remove(f"{TMP}/late_{os.path.basename(p)}")
    return u, v, np.where(np.isfinite(A), A, -999.)
u, v, full = maps("full")
gap = float(q["dist"]) - 20
W = S.walls_of("G502", side) + S.walls_of("G502", side, True)
free = lambda z: [i for i, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - z) <= .35 for w in W)]
near = lambda A, k, z, r=.12: A[k, np.abs(v - z) <= r].max()

print(f"{side}: garden depth {gap:.2f} m")
for name, z in (("copy depth", gap), ("control 1.35 m", 1.35)):
    for tag, A in [("both rows", full)] + [(f"row {r} m", maps(f"r{r}", rows=np.abs(h - r) < .05)[2]) for r in (2.3, 2.8)]:
        val = np.array([near(A, k, z) for k in free(z)])
        print(f"  [P2.1.2] {name:14s} {tag:10s}: median {np.median(val):6.1f} dB, over -32 in {np.mean(val > -32):.0%} of {len(val) * .1:.1f} m of lanes")

df = fr[1] - fr[0]; lo = maps("lo", tones=fr <= 2.4e9)[2]; hi = maps("hi", tones=fr >= 4.0e9)[2]
def peak(k, z):
    """depth index of the strongest point of the full map within 0.15 m of z"""
    j = np.flatnonzero(np.abs(v - z) <= .15); return j[np.argmax(full[k, j])] if len(j) else None
def width(k, j):
    a = b = j
    while a > 0 and full[k, a - 1] > full[k, j] - 6: a -= 1
    while b < len(v) - 1 and full[k, b + 1] > full[k, j] - 6: b += 1
    return (b - a) * (v[1] - v[0])
def feats(places):
    T, Wd = [], []
    for k, z in places:
        j = peak(k, z)
        if j is None or full[k, j] <= -32: continue            # only places loud enough to be drawn
        s = slice(max(j - 3, 0), j + 4); T.append(hi[k, s].max() - lo[k, s].max()); Wd.append(width(k, j))
    return np.array(T), np.array(Wd)
def sep(a, b):
    b = np.sort(b); p = float((.5 * (np.searchsorted(b, a) + np.searchsorted(b, a, "right")) / len(b)).mean()); return max(p, 1 - p)
P = F.places(dict(u=u, W=W))
wall_at = [(k, z + .15) for k, m in enumerate(P) for z in m if abs(z + .15 - gap) > .35]
walls = feats(wall_at)
mv = [(k, z + 1.15) for k, m in enumerate(P) for z in m if abs(z + 1.15 - gap) > .35 and not any(abs(z + 1. - y) <= .35 for y in m) and z + 1.15 < v[-1]]
moved = feats(mv)
# other false places: peaks of each lane over -32 dB, more than 0.45 m from every wall there and from the garden depths
other = []
for k in range(len(u)):
    a = full[k]
    for j in range(1, len(v) - 1):
        if a[j] > -32 and a[j] >= a[j - 1] and a[j] > a[j + 1] and abs(v[j] - gap) > .25 and abs(v[j] - 2 * gap) > .25 and not any(abs(v[j] - y - .15) <= .45 for y in P[k]): other.append((k, v[j]))
false = feats(other)
print(f"  wall places {len(wall_at)}, loud {len(walls[0])}; moved 1.0 m places {len(mv)}, loud {len(moved[0])}; other loud false peaks {len(false[0])}")
copy = feats([(k, gap) for k in free(gap)])
for n, i, unit, row in (("high minus low", 0, "dB", "P2.5.5"), ("width", 1, "m", "P2.5.19")):
    a, m, c, o = walls[i], moved[i], copy[i], false[i]
    print(f"  [{row}] {n}: walls median {np.median(a):.2f} {unit}, garden copy {np.median(c):.2f}, other false peaks {np.median(o):.2f} | walls against copy {sep(a, c):.2f}, against other false {sep(a, o):.2f}")
