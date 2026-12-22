"""Mole: what the cut at 6 dB (all four low rows) hits, by door state and by furniture standing before the wall. Practice houses only."""
import sys, numpy as np
sys.path[:0] = ["sim", "sim/lab"]
import mole_cut as M
for h, ax in (a.split(":") for a in sys.argv[1:]):
    rows = M.call(h, ax, "low4", 6, 4); V = M.villa(h)
    far = 15.0 if ax == "y" else float(V.OUT["depth"])
    tall, low, none, doors = [0, 0], [0, 0], [0, 0], {}
    for t, k, m, side in rows:
        u, at = m[0], m[3]; own = at if side in ("west", "front") else far - at
        if t == "wall":
            top = 0.0
            for f in V.FURNITURE:
                if f["cls"] == "door" or f["box"][4] > 3: continue
                x0, x1, y0, y1, z0, z1 = f["box"]
                p0, p1, a0, a1 = (x0, x1, y0, y1) if ax == "y" else (y0, y1, x0, x1)
                if side in ("east", "back"): p0, p1 = far - p1, far - p0
                if p1 <= own + 0.1 and a0 - 0.2 <= u <= a1 + 0.2: top = max(top, z1)
            b = tall if top > 1.2 else low if top > 0 else none
            b[0] += k == "doorway"; b[1] += 1
        elif t == "door":
            for w in V.WALLS:
                if w["axis"] == ax and w.get("grp") == "in" and abs(w["at"] - at) <= .3:
                    for i, (a, c) in enumerate(w["doors"]):
                        if a <= u <= c:
                            shut = any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)
                            d = doors.setdefault((w["name"], i, "shut" if shut else "open"), [0, 0, 0]); d[0] += k == "doorway"; d[1] += k == "can't tell"; d[2] += 1
    for n, b in (("no furniture before it", none), ("low furniture (to 1.2 m)", low), ("tall furniture (over 1.2 m)", tall)):
        print(f"{h} wall with {n:28s}: cut {b[0] * .1:4.1f} of {b[1] * .1:4.1f} m")
    for k, d in doors.items():
        print(f"{h} door {k}: cut {d[0] * .1:.1f}, can't tell {d[1] * .1:.1f}, of {d[2] * .1:.1f} m drawn across it")
