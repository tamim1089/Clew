"""Bee: what can house rules remove at all? Statistics over 200 generated practice villas (seeds 600 to 799, never scanned, no radar).
(1) share of ground floor area where a standing person cannot be (wall or tall furniture); (2) how strong the habit "a wall stands here" is;
(3) door, wall and room numbers the generator actually uses. Usage: python sim/lab/bee_rules.py"""
import sys; sys.path.insert(0, "sim")
import numpy as np, villa_gen as G
C = 0.05; blocked = []; wallsh = []; tall = []; doors = []; nin = []; gaps = []; Hx = np.zeros(150); Hy = np.zeros(125); Ny = np.zeros(125); N = 0
for s in range(600, 800):
    v = G.make(s); D = v["OUT"]["depth"]; X, Y = np.meshgrid(np.arange(C / 2, 15, C), np.arange(C / 2, D, C)); W = np.zeros(X.shape, bool); F = np.zeros(X.shape, bool); N += 1
    inner = [w for w in v["WALLS"][4:] if w["z"][0] < .1 and w["axis"] in "xy"]; nin.append(len(inner))
    for w in inner:
        u, t = (X, Y) if w["axis"] == "x" else (Y, X); on = (np.abs(t - w["at"]) <= w.get("t", .1) / 2) & (u >= w["a"]) & (u <= w["b"])
        for d in w.get("doors", []): on &= ~((u > d[0]) & (u < d[1])); doors.append(d[1] - d[0])
        W |= on
    for x in np.arange(.5, 15, .1):
        if any(w["axis"] == "y" and abs(w["at"] - x) < .1 for w in inner): Hx[int(x / .1)] += 1
    for y in np.arange(.5, min(D - .4, 12.4), .1):
        Ny[int(y / .1)] += 1
        if any(w["axis"] == "x" and abs(w["at"] - y) < .1 for w in inner): Hy[int(y / .1)] += 1
    for f in v["FURNITURE"]:
        b = f["box"]
        if b[4] < 1.0 and b[5] > 1.2 and f["cls"] not in ("door",): F |= (X >= b[0]) & (X <= b[1]) & (Y >= b[2]) & (Y <= b[3])
    for ax in "xy":
        a = sorted(w["at"] for w in inner if w["axis"] == ax); gaps += list(np.diff(a))
    blocked.append((W | F).mean()); wallsh.append(W.mean()); tall.append((F & ~W).mean())
q = lambda a: np.percentile(a, [5, 50, 95]).round(2).tolist()
print(f"villas {N} | area where a standing person cannot be: median {100 * np.median(blocked):.1f} % (walls {100 * np.median(wallsh):.1f}, tall furniture {100 * np.median(tall):.1f})")
px = Hx[5:145] / N; py = Hy[5:][Ny[5:] > 100] / Ny[5:][Ny[5:] > 100]
print(f"habit: chance of an inner wall within 0.1 m of a given place: across the width mean {px.mean():.2f} max {px.max():.2f}; across the depth mean {py.mean():.2f} max {py.max():.2f}")
print(f"inner walls on the ground floor 5/50/95 %: {q(nin)} | door width m {q(doors)} min {min(doors):.2f} max {max(doors):.2f} | distance between parallel inner walls m {q(gaps)}")
# (4) do upper walls stand on ground walls in our practice villas? (frame practice says often; a two-floor rule can only be tested if the villas obey it)
on = tot = 0
for s in range(600, 800):
    w = [q for q in G.make(s)["WALLS"][4:] if q["axis"] in "xy"]; lo = [q for q in w if q["z"][0] < .1]
    for u in (q for q in w if q["z"][0] > 3):
        for t in np.arange(u["a"], u["b"], .1):
            tot += 1; on += any(q["axis"] == u["axis"] and abs(q["at"] - u["at"]) <= .15 and q["a"] <= t <= q["b"] for q in lo)
print(f"upper inner wall metres standing within 0.15 m of a ground floor inner wall: {100 * on / tot:.0f} %")
for f in (1.6, 3.2, 4.8): print(f"phase: at {f} GHz a wall placed {1000 * 3e8 / f / 1e9 / 8:.0f} mm wrong turns the echo phase by 90 degrees (two way)")
