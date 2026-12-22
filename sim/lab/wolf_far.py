"""Wolf: people and cats found from about 20 m outside the garden wall. CALCULATED, not simulated, nothing measured.
PREDICTION (written 2026-12-22 23:05, before the first run), 2.4 GHz at 25 mW, people lying/sitting/standing one third each:
two opposite units, 8 min: standing found 0.8, sitting 0.3, lying 0.15; one unit 2 min: standing 0.4; 1 microwatt: under 0.05 everywhere.
KILL for the whole table: if traced people from 20 m come out more than 10 dB under this, or the unit's own shake is not removed, none of it holds.
Method: per-body summed echo from the saved G501 sim (1 m, 4 sides, 32 places x 2 min, 1 microwatt), scaled by geometry (1/r^4, 14 dB per inner wall two ways,
chest facing as in the sim: 0.2 + 0.8 cos) on G501 to G505 ground floors, unit minutes, and radio power (+46 dB for 25 mW at 2.4 GHz, from claude_far_sums). Found = today's rule, summed echo >= 82."""
import os, json, glob, importlib, sys, numpy as np
sys.path[:0] = ["sim"]; rng = np.random.default_rng(7)
R = [json.loads(l) for f in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_G501_*.jsonl")) for l in open(f)]
S = {k: np.array([sum(r["own"][x]) for r in R for x, p in enumerate(r["post"]) if p == k]) for k in ("standing", "sitting", "lying")}
def walls(W, p, q):
    n = 0
    for w in W:
        k = 1 if w["axis"] == "x" else 0; d = q[k] - p[k]
        if abs(d) < 1e-9: continue
        t = (w["at"] - p[k]) / d
        if 0.01 < t < 0.999 and w["a"] <= p[1 - k] + t * (q[1 - k] - p[1 - k]) <= w["b"]: n += 1
    return n
G = []          # per body spot: [far f per side (4)], near reference
for v in ("G501", "G502", "G503", "G504", "G505"):
    os.environ.update(VILLA=v, HARD="1"); import villa as V; importlib.reload(V)
    D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); W = [w for w in V.WALLS if w["z"][0] < 1]
    def units(out, along): return [[(a, -out) for a in along(15)], [(a, D + out) for a in along(15)], [(-out, a) for a in along(D)], [(15 + out, a) for a in along(D)]]
    far = units(22.1, lambda L: (L / 2 - 10, L / 2, L / 2 + 10)); near = units(1.0, lambda L: np.linspace(.5, L - .5, 8))
    for _ in range(120):
        p = np.array([rng.uniform(.4, 14.6), rng.uniform(.4, D - .4)]); face = rng.uniform(0, 2 * np.pi); e = np.array([np.cos(face), np.sin(face)])
        def f(u):
            u = np.array(u); r = np.hypot(*(u - p)); n = max(walls(W, p, u) - 1, 0); br = .2 + .8 * max(float((u - p) @ e / r), 0); return r ** -4 * 10 ** (-1.4 * n) * br ** 2
        G.append(([np.mean([f(u) for u in s]) for s in far], np.mean([f(u) for s in near for u in s])))
F = np.array([g[0] for g in G]); N = np.array([g[1] for g in G]); SIDES = {"one unit": [0], "two, neighbouring sides": [0, 2], "two, opposite sides": [0, 1]}
def found(post, cfg, T, gain, extra=0.0):
    ratio = F[:, SIDES[cfg]].sum(1) * T / (64 * N) * 10 ** ((gain + extra) / 10); return float((S[post][:, None] * ratio[None] >= 82).mean())
print("body spots", len(G), "| median four-side geometry: far against 1 m, dB", round(float(np.median(10 * np.log10(F.mean(1) / N))), 1))
for gain, name in ((46, "2.4 GHz 25 mW"), (0, "1 microwatt")):
    print(f"\n{name} | minutes per unit | standing | sitting | lying | cat asleep (false) | false copies of people")
    for cfg in SIDES:
        for T in (2, 8, 16):
            a, b, c = (found(k, cfg, T, gain) for k in S); cat = found("sitting", cfg, T, gain, -12)          # cat: -4 dB size, -8 dB breathing 2 against 5 mm
            print(f"{cfg:24s}| {T:2d} | {a:.2f} | {b:.2f} | {c:.2f} | {cat:.2f} per cat | {.19 * (a + b + c):.2f} per 3 people")
print("\nfor comparison, same spots, 1 microwatt, 4 sides at 1 m, 64 min:", {k: round(float((S[k] >= 82).mean()), 2) for k in S})
print("height error at 27 m from two rows, m (rows apart 0.5 / 3.7 m; distance error 1 or 4.7 cm):", [f"{27 * 1.41 * sd / dz:.2f}" for dz in (.5, 3.7) for sd in (.01, .047)])
print("\nADDED after Raven's line check: below about 6 m height the line to a person 3 m inside goes through the garden wall too. 25 mW, garden wall -25 dB two ways (guess, as the house wall), standing/sitting/lying:")
for cfg in SIDES:
    print(f"  {cfg:24s}", " | ".join(f"{T} min " + "/".join(f"{found(k, cfg, T, 46, -25):.2f}" for k in S) for T in (2, 8, 16)))
