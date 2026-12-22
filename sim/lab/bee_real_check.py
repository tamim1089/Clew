"""Bee: load test for R01 and R02 through the patched villa.py with HARD=1, walls behind walls (also G501 to G505), and a plot.
Run: python sim/lab/bee_real.py check [plot_folder]"""
import os, sys, importlib
import numpy as np
import bee_real, villa_gen
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def hidden(walls, axis):
    """Ground floor inner walls of one direction: share of their metres with another such wall in front from BOTH sides."""
    I = [w for w in walls if w["z"][0] == 0 and w["axis"] == axis and not (w.get("outer") or w["name"] in ("facade", "back", "west", "east"))]
    tot = hid = 0
    for w in I:
        for s in np.arange(w["a"] + .025, w["b"], .05):
            others = [o for o in I if o is not w and o["a"] <= s <= o["b"]]
            tot += 1; hid += any(o["at"] < w["at"] - .3 for o in others) and any(o["at"] > w["at"] + .3 for o in others)
    return 100 * hid / max(tot, 1), tot * .05


def behind_one(walls, axis):
    """Same walls: share hidden seen from the low side, and from the high side (west / east, or front / back)."""
    I = [w for w in walls if w["z"][0] == 0 and w["axis"] == axis and not (w.get("outer") or w["name"] in ("facade", "back", "west", "east"))]
    tot = lo = hi = 0
    for w in I:
        for s in np.arange(w["a"] + .025, w["b"], .05):
            others = [o for o in I if o is not w and o["a"] <= s <= o["b"]]
            tot += 1; lo += any(o["at"] < w["at"] - .3 for o in others); hi += any(o["at"] > w["at"] + .3 for o in others)
    return 100 * lo / max(tot, 1), 100 * hi / max(tot, 1)


plots = sys.argv[2] if len(sys.argv) > 2 else None
for name in ("R01", "R02"):
    os.environ.update(VILLA=name, HARD="1", SIDE="west", DIST_M="1.0")
    sys.modules.pop("villa", None); V = importlib.import_module("villa")
    W, D = V.OUT["width"], V.OUT["depth"]
    for w in V.WALLS:
        assert V.wall_pieces(w), w["name"]
        for q in list(w["doors"]) + [x[:2] for x in w["windows"]]: assert w["a"] - .01 <= q[0] < q[1] <= w["b"] + .01, (name, w["name"], q)
    import villa_hard as H
    for w in V.WALLS:
        for c in H.cells(w, V.FLOOR, V.DOOR_TOP).values():
            for a, b, c0, c1 in c: assert w["a"] - .01 <= a < b <= w["b"] + .01, (name, w["name"], a, b)
    for f in V.FURNITURE:
        b = f["box"]; assert b[0] < b[1] and b[2] < b[3] and b[4] < b[5], f
    print(f"{name}: {W} x {D} m, {len(V.WALLS)} walls, {len(V.FURNITURE)} things, {len(V.PEOPLE)} living, draw {V.OUT['draw']}, gaps {V.GAPS}, block {V.HARD_INFO['block_db']} dB, damp {V.HARD_INFO['damp_db']} dB")
    if plots:
        fig, ax = plt.subplots(1, 2, figsize=(14, 8.5))
        for fl in (0, 1):
            a = ax[fl]; z = 1.3 + 3.5 * fl
            for w in V.WALLS:
                if not (w["z"][0] <= z <= w["z"][1]): continue
                for s0, s1, z0, z1 in V.wall_pieces(w):
                    if z0 <= z <= z1:
                        a.plot(*(([s0, s1], [w["at"]] * 2) if w["axis"] == "x" else ([w["at"]] * 2, [s0, s1])), color="black", lw=4 if w.get("outer") else 2, solid_capstyle="butt")
                for s0, s1, z0, z1, _ in w["windows"]:
                    if z0 > 3.5 * fl and z0 < 3.5 * (fl + 1):
                        a.plot(*(([s0, s1], [w["at"]] * 2) if w["axis"] == "x" else ([w["at"]] * 2, [s0, s1])), color="tab:blue", lw=2)
            st = V.STAIRS; a.add_patch(plt.Rectangle((st["x"][0], st["y"][0]), st["x"][1] - st["x"][0], st["y"][1] - st["y"][0], fill=False, hatch="|||"))
            a.set_title(f"{name} {'upper' if fl else 'ground'} floor (m), blue = window"); a.set_aspect("equal"); a.set_xlim(-.4, W + .4); a.set_ylim(-.4, D + .4)
        fig.tight_layout(); fig.savefig(f"{plots}/{name}.png", dpi=80); plt.close(fig)

print("\nground floor inner walls hidden behind other walls, % of their length")
print("house | front-to-back: from west, from east, from both | left-to-right: from front, from back, from both")
os.environ.pop("VILLA")
for name, walls in [(n, bee_real.make(k)["WALLS"]) for k, n in ((1, "R01"), (2, "R02"))] + [(f"G{s}", villa_gen.make(s)["WALLS"]) for s in range(501, 506)]:
    cells = []
    for axis in ("y", "x"):
        lo, hi = behind_one(walls, axis); both, m = hidden(walls, axis); cells.append(f"{lo:.0f}, {hi:.0f}, {both:.0f} (of {m:.1f} m)")
    print(f"{name} | {cells[0]} | {cells[1]}")
