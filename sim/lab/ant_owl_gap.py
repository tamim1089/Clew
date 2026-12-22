"""Owl's far table (people_owl_far.py, unchanged on disk) with one input at a time moved towards Wolf's. Calculated. Ground floor and all floors, 2.8 m, two units 8 min.
Run: ... ant_owl_gap.py <owl geo dir with far/levels.json> variant [variant ...]"""
import sys, json, numpy as np; sys.path.insert(0, "sim/lab")
geo, names = sys.argv[1], sys.argv[2:]; sys.argv = [sys.argv[0], geo]
import people_owl_far as F
level = json.load(open(f"{geo}/far/levels.json"))["two units 8 min"]
for name in names:
    F.WALL_H, F.THROUGH = 2.0, 25.0; gain = 52
    if "nopanel" in name: gain = 46
    if "walled" in name: F.WALL_H = 30.0                                    # the line never gets over: every body through 25 dB, as Wolf has it
    B = F.far_bodies(2.8); r = F.found(B, F.PLANS["two units 8 min"], level, gain)
    lo = [b["loss"].min() for b in B if b["post"] == "standing" and b["fl"] == 0]
    print(f"{name:16s} gain {gain}: ground floor standing {r['standing ground']:.2f} sitting {r['sitting ground']:.2f} | both floors {r['standing']:.2f} {r['sitting']:.2f} | garden wall, ground floor standing, best side, middle {np.median(lo):.0f} dB", flush=True)
