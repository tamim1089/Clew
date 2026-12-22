"""Harder, more realistic version of any villa: HARD=1 with VILLA=A, B or G1 ... in sim/villa.py.

Adds what a real Gulf villa has and the first villas lack. Numbers come from sim/hard_numbers.json (low, likely, high with
a source or the word estimate); each villa draws its own values, and the imager is never told any of them.
 1 concrete frame flush in the outer walls: columns and a beam under each slab, with the loss NIST measured
 2 beams over some inner walls          5 gypsum ceiling and metal air ducts above it
 3 closed wooden doors, some steel front doors   6 garden wall of random height with metal gates
 4 coated glass in every window         7 outside air-conditioning units, and the neighbour's walls and a car behind the walker
 9 on the inner walls: split air conditioners, mirrors and televisions (metal), and water heaters above the ceiling
 8 block walls whose delay and loss differ from the design values, separately for garden, outer and inner walls
HARD_OFF=beam,column,duct,clutter,ceiling,doors,glass,gates,behind,units,block switches single items off, to see which one hurts.
Usage: python sim/villa_hard.py   -> self-check over seeds 1 to 200
"""
import os
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(HERE, "hard_numbers.json")))
OFF = set(filter(None, os.environ.get("HARD_OFF", "").split(",")))
ETA = 376.73


def sigma_for(db, eps, t):
    """Conductivity (S/m) that gives db of one-way loss in a slab of thickness t (plane wave, no reflection loss)."""
    return db / 8.686 / t * 2 * np.sqrt(eps) / ETA


def make(v, seed, hb_eps):
    r = np.random.default_rng([2026, 12, 16, 77, seed])
    tri = lambda k: round(float(r.triangular(N[k]["low"], N[k]["likely"], N[k]["high"])), 3)
    u = lambda a, b: round(float(r.uniform(a, b)), 3)
    W, F1 = 15.0, 3.5
    D = next(w["at"] for w in v["WALLS"] if w["name"] == "back"); st = v["STAIRS"]
    beam, conc, glass, door = tri("edge_beam_depth_m"), tri("concrete_200mm_loss_db_3p2ghz"), tri("coated_glass_loss_db_3ghz"), tri("wood_door_loss_db_3ghz")
    ceil, dw, dh, bh = tri("false_ceiling_height_m"), tri("duct_width_m"), tri("duct_height_m"), tri("boundary_wall_height_m")
    block = tri("block_200mm_loss_db_3p2ghz"); damp = tri("block_damp_extra_loss_db") * (r.random() < 0.5); damp = float(os.environ["DAMP_DB"]) if "DAMP_DB" in os.environ else damp      # DAMP_DB: same villa with another damp loss (test of its effect only)
    epsf = {g: u(0.85, 1.15) for g in ("bnd", "out", "in")}; spread = {g: u(0.85, 1.15) for g in epsf}
    info = dict(beam_m=beam, concrete_db=conc, glass_db=glass, door_db=door, ceiling_m=ceil, garden_wall_m=bh, block_db=block, damp_db=round(float(damp), 2), eps_factor=epsf)
    custom = dict(v["CUSTOM"]); custom["rc"] = (5.24, sigma_for(conc, 5.24, 0.20), 0.20)
    custom["door_wood"] = (2.0, sigma_for(door / 2, 2.0, 0.02), 0.02)           # a leaf is a closed box: two faces
    custom["coat"] = (6.0, (10 ** (glass / 20) - 1) * 2 / ETA / 1e-5, 1.0e-5)   # thin conducting film on the glass
    walls = [dict(w) for w in v["WALLS"]]; extra = []
    box = lambda name, b, mat, cls: extra.append(dict(name=name, box=tuple(round(float(q), 3) for q in b), mat=mat, cls=cls))
    cols = [x for x in np.arange(0.0, W + 1e-6, 5.0)]
    for w in walls:
        outer = w["name"] in ("facade", "back", "west", "east"); w["grp"] = "out" if outer else "in"
        long = cols if w["axis"] == "x" else [0.0, D / 2, D]
        w["rc_s"] = [] if "column" in OFF or not outer else [(max(w["a"], c - 0.15), min(w["b"], c + 0.15)) for c in long]
        tops = [F1, 2 * F1] if outer else [w["z"][1]]
        w["rc_z"] = [] if "beam" in OFF or (not outer and r.random() < 0.5) else [(round(q - beam, 3), q) for q in tops]
        if "glass" not in OFF:
            w["windows"] = [(a, b, z0, z1, "coat") for a, b, z0, z1, _ in w.get("windows", [])]
        for k, (a, b) in enumerate(w["doors"]):
            shut = outer or r.random() < 0.7; metal = outer and r.random() < N["front_door_metal_share"]["likely"]
            if "doors" in OFF or not shut:
                continue
            z = w["z"][0] if not outer else 0.0; s = (a + 0.02, b - 0.02); p = (w["at"] - 0.02, w["at"] + 0.02)
            box(f"door_{w['name']}_{k}", (*(s + p if w["axis"] == "x" else p + s), z + 0.01, z + 2.09), "itu_metal" if metal else "door_wood", "door")
    ceilings = []
    for fl in (0, 1):
        z = round(fl * F1 + min(ceil, F1 - 0.15), 3); hx0, hx1, hy0, hy1 = st["x"][0], st["x"][1], 0.4, 4.6
        if "ceiling" not in OFF and r.random() < N["false_ceiling_share"]["likely"]:
            ceilings += [[(a, c, z), (b, c, z), (b, e, z), (a, e, z)] for a, b, c, e in
                         ((0, hx0, 0, hy1), (hx1, W, 0, hy1), (hx0, hx1, 0, hy0), (0, W, hy1, D)) if b - a > 0.05]
            if "duct" not in OFF:                          # one main duct along the house, two branches toward the street
                y = u(4.9, D - 1.5); x0 = u(0.5, 4.0); x1 = u(9.0, W - 0.5); zt = fl * F1 + F1 - 0.12; zb = max(z + 0.02, zt - dh)
                box(f"duct_main_{fl}", (x0, x1, y, y + dw, zb, zt), "itu_metal", "duct")
                for k in range(2):
                    x = u(x0, x1 - 0.3)
                    if not (hx0 - 0.5 < x < hx1 + 0.2):
                        box(f"duct_branch_{fl}{k}", (x, x + 0.25, u(1.0, 3.0), y - 0.02, max(zb, zt - 0.2), zt), "itu_metal", "duct")
    bnd = dict(v["BOUNDARY"], z=(0, bh), grp="bnd", rc_s=[], rc_z=[])
    if "gates" not in OFF:
        gw = tri("vehicle_gate_width_m"); g0 = u(0.3, W - gw - 2.5) if r.random() < 0.5 else u(2.5, W - gw - 0.3)
        pg = u(g0 + gw + 0.6, W - 1.1) if g0 + gw + 0.6 < W - 1.1 and (g0 < 2.0 or r.random() < 0.5) else u(0.2, g0 - 1.4)
        bnd["doors"] = sorted([(g0, round(g0 + gw, 3)), (pg, round(pg + 1.0, 3))]); info["gates"] = bnd["doors"]; top = min(2.09, bh - 0.02)
        for k, (a, b) in enumerate(bnd["doors"]):
            box(f"gate_{k}", (a + 0.02, b - 0.02, bnd["at"] - 0.03, bnd["at"] + 0.03, 0.05, top), "itu_metal", "gate")
    if "units" not in OFF:
        for k in range(2):
            x = u(0.3, W - 1.3); box(f"ac_unit_{k}", (x, x + 0.9, -0.60, -0.25, 0.1, 0.9), "itu_metal", "unit")
    if "clutter" not in OFF:
        for k in range(8):                                 # on a random inner wall, on either side of it
            w = walls[int(r.integers(4, len(walls)))]; kind = ("split_ac", "mirror", "tv")[k % 3]
            L, t, z0, z1 = {"split_ac": (0.9, 0.22, 2.15, 2.45), "mirror": (1.2, 0.03, 0.3, 2.0), "tv": (1.3, 0.06, 0.9, 1.65)}[kind]
            if w["b"] - w["a"] < L + 0.4:
                continue
            a = u(w["a"] + 0.2, w["b"] - 0.2 - L)
            if any(a < e + 0.05 and a + L > s - 0.05 for s, e in w["doors"]):
                continue
            side = 1 if r.random() < 0.5 else -1; p = sorted((w["at"] + side * 0.06, w["at"] + side * (0.06 + t))); s = (a, a + L)
            box(f"{kind}_{k}", (*(s + tuple(p) if w["axis"] == "x" else tuple(p) + s), w["z"][0] + z0, w["z"][0] + z1), "itu_metal", "metal")
        for k in range(2):
            x, y = u(0.5, W - 1.5), u(2.0, D - 1.0); box(f"water_heater_{k}", (x, x + 0.8, y, y + 0.35, min(ceil + 0.03, 3.1), 3.42), "itu_metal", "metal")
    behind = []
    if "behind" not in OFF:                                # across the street: garden wall, house front, a parked car
        road = u(9.0, 15.0); y = round(bnd["at"] - road, 3); info["street_m"] = road
        wl = lambda n, at, z: dict(name=n, axis="x", at=at, a=-10.0, b=25.0, z=z, t=0.20, mat="hollow_block", doors=[], windows=[], grp="out", rc_s=[], rc_z=[])
        behind = [wl("behind_garden", y, (0, u(1.8, 3.0))), wl("behind_house", round(y - u(2.0, 4.0), 3), (0, 7.0))]
        x = u(0.0, W - 4.5); box("behind_car", (x, x + 4.5, -6.6 + bnd["at"] + 2.0, -4.8 + bnd["at"] + 2.0, 0.3, 1.5), "itu_metal", "car")
    base = sigma_for(block, hb_eps, 0.20); wet = sigma_for(block + damp, hb_eps, 0.20)
    sig = {"bnd": wet * spread["bnd"], "out": wet * spread["out"], "in": base * spread["in"]}
    if "block" in OFF:
        epsf, sig = {}, {}
    out = dict(WALLS=walls, BOUNDARY=bnd, BOUNDARY_H=bh, FURNITURE=v["FURNITURE"] + extra, CUSTOM=custom, COLUMNS=v["COLUMNS"] if "column" in OFF else [],
                CEILINGS=ceilings, BEHIND=behind, EPSF=epsf, HB_SIG=sig, CONCRETE="rc", HARD_INFO=info)
    if v.get("OUT"):                                       # G401 on: the other garden walls, neighbours, units and damp
        import villa_real
        return villa_real.hard(out, v, seed)
    return out


def cells(w, floors, door_top):
    """Split a wall into block and concrete rectangles on one common grid: {"block": [(s0, s1, z0, z1)], "rc": [...]}."""
    z0w, z1w = w["z"]; fl = [a for a, b in floors if a >= z0w - 1e-6 and b <= z1w + 1e-6] or [z0w]
    holes = [(a, b, f, f + door_top) for f in fl if f == 0.0 or w["name"].startswith("f_") for a, b in w["doors"]]
    holes += [tuple(q[:4]) for q in w.get("windows", [])]
    xs = sorted({w["a"], w["b"], *[q for h in holes for q in h[:2]], *[q for s in w["rc_s"] for q in s]})
    zs = sorted({z for z in {z0w, z1w, *[q for h in holes for q in h[2:]], *[q for s in w["rc_z"] for q in s]} if z0w <= z <= z1w})
    out = {"block": [], "rc": []}
    for a, b in zip(xs[:-1], xs[1:]):
        for c, d in zip(zs[:-1], zs[1:]):
            x, z = (a + b) / 2, (c + d) / 2
            if not any(h[0] <= x <= h[1] and h[2] <= z <= h[3] for h in holes):
                out["rc" if any(s <= x <= e for s, e in w["rc_s"]) or any(s <= z <= e for s, e in w["rc_z"]) else "block"].append((a, b, c, d))
    return out


if __name__ == "__main__":
    import villa as V, villa_gen as G
    area = lambda L: sum((b - a) * (d - c) for a, b, c, d in L)
    for s in range(1, 201):
        g = G.make(s); base = dict(CUSTOM=V.CUSTOM, BOUNDARY=dict(V.BOUNDARY, doors=[]), **g); h = make(base, s, V.HB_EPS)
        assert make(base, s, V.HB_EPS) == h                 # the same seed gives the same villa
        for w in h["WALLS"] + ([h["BOUNDARY"]] if h["BOUNDARY_H"] > V.DOOR_TOP else []):   # wall_pieces cuts gates at 2.1 m
            c = cells(w, V.FLOOR, V.DOOR_TOP); assert abs(area(c["block"]) + area(c["rc"]) - area(V.wall_pieces(w))) < 1e-6, (s, w["name"])
        for f in h["FURNITURE"]:
            b = f["box"]; assert b[0] < b[1] and b[2] < b[3] and b[4] < b[5], (s, f)
        fac = h["WALLS"][0]; assert "beam" in OFF or cells(fac, V.FLOOR, V.DOOR_TOP)["rc"]
    print("villa_hard selftest ok: 200 villas;", "example", h["HARD_INFO"])
