"""Fox, FROZEN claim (docs/debate/agents/fox/furniture.md): two classes from one spot's level by antenna row, places given.
fox_furnstop.py list <villa>   spots from scene geometry only, no scan read
fox_furnstop.py run  <villa>   needs results/neon/raw_hollow_<villa>_west_low_v1_base.npz and ..._west_d100_noext_fb40.npz
drop = stronger of rows 0.5 and 0.8 minus row 2.0, dB against the outer wall in each row. drop >= 10: stops below 2 m. Else: goes up to 2 m. SIMULATED."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as T
mode, villa = sys.argv[1:3]
Hs = T.house_from_villa(villa); walls = [w for w in Hs["walls"] if w["axis"] == "y"]
def cover(w, lo, hi):                                                   # share of [lo, hi] behind the solid part of wall w
    ov = max(min(hi, w["b"]) - max(lo, w["a"]), 0) - sum(max(min(hi, d1) - max(lo, d0), 0) for d0, d1, s in w["doors"] if s == "open")
    return ov / (hi - lo)
spots = []
for p in Hs["pieces"]:
    x0, x1, y0, y1, z0, z1 = p["box"]
    front = [w["name"] for w in walls if w["at"] < x0 and cover(w, y0, y1) > 0.3]
    cls = "up" if z1 >= 1.9 else "stops"
    why = "behind " + ",".join(front) if front else "within 0.6 m of outer wall, not read" if x0 < 0.6 else "read"
    print(f"piece {p['name']:20s} x {x0:5.2f} y {y0:5.2f} to {y1:5.2f} top {z1:4.2f} true {cls:5s} | {why}")
    if why == "read": spots.append((p["name"], x0, y0 + 0.1 * (y1 - y0), y1 - 0.1 * (y1 - y0), cls))
for w in sorted(walls, key=lambda w: w["at"]):
    free = []                                                           # 0.5 m stretches: no door, no nearer wall, no piece within 0.6 m in front
    for y in np.arange(w["a"] + 0.2, w["b"] - 0.69, 0.1):
        if any(min(y + 0.5, d1) - max(y, d0) > 0 for d0, d1, _ in w["doors"]): continue
        if any(o["at"] < w["at"] and cover(o, y, y + 0.5) > 0 for o in walls): continue
        if any(min(y + 0.5, p["box"][3]) > max(y, p["box"][2]) and w["at"] - 0.6 < p["box"][1] <= w["at"] + 0.1 for p in Hs["pieces"]): continue
        free.append(y)
    print(f"wall  {w['name']:20s} x {w['at']:5.2f} y {w['a']:5.2f} to {w['b']:5.2f} | " + (f"read at y {free[len(free) // 2]:.2f} to {free[len(free) // 2] + 0.5:.2f}" if free else "no free stretch open to west"))
    if free: spots.append((w["name"], w["at"], free[len(free) // 2], free[len(free) // 2] + 0.5, "up"))
print("spots read:", len(spots), "| up", sum(s[4] == "up" for s in spots), "| stops", sum(s[4] == "stops" for s in spots))
if mode == "list": sys.exit()
lev = {s[0]: {} for s in spots}
for h, tag in ((0.5, "low_v1_base"), (0.8, "low_v1_base"), (2.0, "d100_noext_fb40")):
    S = T.load(f"results/neon/raw_hollow_{villa}_west_{tag}.npz", 1)
    m = (np.abs(S["tx"][:, 2] - h) < 0.01) & (np.abs(S["rx"][:, 2] - h) < 0.01)
    P, dL, f0 = T.compress(S["H"][m], S["f"]); tx, rx = S["tx"][m], S["rx"][m]; every = np.ones(len(tx), bool)
    f = lambda u, d: np.abs(T.focus_column([P], dL, f0, tx, rx, S["a"], u, d, np.full(len(d), h), every)[0])
    ref = np.median([f(u, np.arange(-0.05, 0.051, 0.01)).max() ** 2 for u in np.arange(1.0, Hs["D"] - 1.0, 0.25)])
    for n, x, a, b, _ in spots:
        lev[n][h] = 10 * np.log10(max(f(u, np.arange(x - 0.1, x + 0.251, 0.02)).max() ** 2 for u in np.arange(a, b + 1e-9, 0.05)) / ref)
ok = {"up": [], "stops": []}
for n, x, a, b, c in spots:
    L = lev[n]; drop = max(L[0.5], L[0.8]) - L[2.0]; got = "stops" if drop >= 10 else "up"; ok[c].append(got == c)
    print(f"{n:20s} true {c:5s} rows 0.5 {L[0.5]:.0f}, 0.8 {L[0.8]:.0f}, 2.0 {L[2.0]:.0f} dB | drop {drop:.0f} -> {got}")
r = {c: (sum(v), len(v)) for c, v in ok.items()}
print("right:", r, "| mean of the two class shares:", round(float(np.mean([np.mean(v) for v in ok.values() if v])), 2))
