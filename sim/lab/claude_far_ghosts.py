"""Which mirror paths make the false lines in a far scan?  Calculated from the true planes, west side.  python sim/lab/claude_far_ghosts.py G502 west 1.02 1.7 2.34 2.8 6.3 6.6
All paths with 1, 3 or 5 mirror hits between planes that face the radar (garden walls, faces, inner walls of both floors), depth as the map shows it: extra way / 2, read modulo 18.74 m. Block delay 0.12 to 0.17 m a wall is left out, so a match is good to about +0.3 m late."""
import sys, os, itertools; sys.path[:0] = ["sim", "sim/lab"]
h, s = sys.argv[1:3]; T = [float(t) for t in sys.argv[3:]]; os.environ.update(HARD="1", VILLA=h, SIDE=s); import villa as V
ax = "y" if s in ("west", "east") else "x"; L = 15. if ax == "y" else float(V.OUT["depth"]); flip = s in ("east", "back"); G = V.GAPS; o = dict(west="east", east="west", front="back", back="front")[s]
P = {}
for w in V.WALLS:
    if w["axis"] == ax:
        d = L - w["at"] if flip else w["at"]; P.setdefault((round(d, 2), "up" if w["z"][0] > 3 else "gr"), []).append(f'{w["name"]}[{w["a"]:.1f}-{w["b"]:.1f}]')
print("planes facing the radar:"); [print(f"  {d:6.2f} {fl} {n}") for (d, fl), n in sorted(P.items())]
Q = {"garden": -G[s], "far garden": L + G[o]}
for (d, fl), n in P.items(): Q[f"{n[0].split('[')[0]}"] = d
amb = 299792458. / (2 * 8e6); N = list(Q)
for t in T:
    hits = []
    for a in N: hits.append((Q[a], 1, a))
    for a, b, c in itertools.product(N, repeat=3):
        if Q[a] > Q[b] < Q[c]: hits.append((Q[a] - Q[b] + Q[c], 3, f"{a} > {b} > {c}"))
    ok = [(abs((d + .15 * 0 - t + amb / 2) % amb - amb / 2), n, round(d, 2), p) for d, n, p in hits]; ok = [q for q in ok if -.05 <= ((t - q[2] + amb / 2) % amb - amb / 2) <= .45]
    print(f"\nline at {t} m:"); [print(f"   {n} hits, true way {d} m{' FOLDED' if d > 15.5 or d < -4 else ''}: {p}") for _, n, d, p in sorted(ok, key=lambda q: (q[1], q[0]))[:9]]
