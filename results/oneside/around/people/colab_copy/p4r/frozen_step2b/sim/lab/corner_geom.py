"""Which corners can a walker see with the HH/VV flip, and would turning the panel help? (modelled, plan view)

For each true corner where a side wall meets a facing wall from the street side, and each walker position on
y = -3, the ray to the corner is checked for: the flip window (both bounce angles under the Brewster angle,
61.9 deg for eps 3.5, so 28.1 to 61.9 deg off the facing wall's normal), the tr38901 element gain two-way
(8 dBi, -12 (phi/65)^2 dB, floor -30 dB), walls, glass and doors crossed (one-way losses below), spreading
R^-4, and the corner's retro aperture (side-wall length x sin(angle)). Energy is summed over positions.
Levels are relative to villa A's (6, 5) corner, which the dual-pol walk found 14.3 dB over noise.
"""
import os, sys, json
import numpy as np
LOSS = {"outer": 13.7, "inner": 8.3, "itu_glass": 2.0, "lowe": 30.0}   # dB one-way; block fitted, glass assumed, lowe as villa.py
BREWSTER = np.degrees(np.arctan(np.sqrt(3.5)))


def walls_of(villa):
    os.environ["VILLA"] = villa
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import importlib, villa as V
    importlib.reload(V)
    return [w for w in V.WALLS if w["z"][0] < 1.5 < w["z"][1]], V


def loss_along(p, q, walls, V, z=1.5):
    """One-way loss (dB) from p to q at height z: boundary wall, plus every wall piece crossed."""
    db = LOSS["outer"] if min(p[1], q[1]) < V.BOUNDARY_Y < max(p[1], q[1]) else 0.0
    for w in walls:
        k = 1 if w["axis"] == "x" else 0                     # coordinate fixed by the wall
        if not (min(p[k], q[k]) < w["at"] < max(p[k], q[k])):
            continue
        s = p[1 - k] + (q[1 - k] - p[1 - k]) * (w["at"] - p[k]) / (q[k] - p[k])
        if not (w["a"] <= s <= w["b"]):
            continue
        if any(d0 <= s <= d1 for d0, d1 in w["doors"]) and z < V.DOOR_TOP:
            continue
        win = [m for s0, s1, z0, z1, m in w.get("windows", []) if s0 <= s <= s1 and z0 <= z <= z1]
        db += LOSS[win[0]] if win else LOSS["outer" if w["t"] >= 0.15 else "inner"]
    return db


def corners(walls):
    """(cx, cy, side-wall length) for side-wall ends on a facing wall, side wall on the street side of it."""
    out = []
    face = [w for w in walls if w["axis"] == "x" and w["at"] > 0.5]
    for s in [w for w in walls if w["axis"] == "y" and 0.5 < w["at"] < 14.5]:
        for f in face:
            if abs(s["b"] - f["at"]) < 1e-6 and f["a"] - 1e-6 <= s["at"] <= f["b"] + 1e-6:
                piece = s["b"] - max([s["a"]] + [d1 for d0, d1 in s["doors"] if d1 <= s["b"]])
                out.append((s["at"], f["at"], piece))
    return out


def energy(c, walls, V, yaw_deg, xs=np.arange(-3, 18.01, 0.1)):
    cx, cy, b = c; e = 0.0; seen = []
    for xw in xs:
        phi = np.degrees(np.arctan2(cx - xw, cy - V.WALK_Y))
        if not (90 - BREWSTER < abs(phi) < BREWSTER):
            continue
        q = np.array([cx - 0.3 * np.sign(cx - xw), cy - 0.3])  # stop just short of the corner's own walls
        L = loss_along(np.array([xw, V.WALK_Y]), q, walls, V)
        off = phi - yaw_deg * np.sign(phi) if yaw_deg else phi  # a chevron panel: each half turned toward its side
        g = 2 * (8 - min(12 * (off / 65) ** 2, 30))
        R = np.hypot(cx - xw, cy - V.WALK_Y)
        p = g - 2 * L - 40 * np.log10(R) + 20 * np.log10(b * np.sin(np.radians(abs(phi))))
        e += 10 ** (p / 10); seen.append((round(float(xw), 1), round(float(p), 1)))
    return 10 * np.log10(e + 1e-30), seen


ref = None; out = {}
for villa in ("A", "B"):
    walls, V = walls_of(villa)
    for c in corners(walls):
        for yaw in (0, 40):
            e, seen = energy(c, walls, V, yaw)
            if villa == "A" and c[:2] == (6.0, 5.0) and yaw == 0:
                ref = e
            out[f"{villa} corner ({c[0]:g}, {c[1]:g}) side {c[2]:.1f} m, panel {'chevron 40' if yaw else 'straight'}"] = (e, seen)
res = {}
for k, (e, seen) in out.items():
    best = max(seen, key=lambda s: s[1]) if seen else None
    res[k] = {"predicted_db_over_noise": round(14.3 + e - ref, 1), "positions": len(seen), "best_position": best}
    print(f"{k:55s} {14.3 + e - ref:6.1f} dB  from {len(seen)} spots, best {best}")
json.dump({"status": "modelled", "loss_db_one_way": LOSS, "reference": "villa A (6, 5) corner at 14.3 dB, dual-pol walk",
           "corners": res}, open(os.path.join(os.path.dirname(__file__), "../../results/oneside/corner_geom.json"), "w"), indent=1)
