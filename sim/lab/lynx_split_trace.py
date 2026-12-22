"""Lynx: does a split pair lose the front-wall mirror? Static scene, one sender, one listener, no people. SIMULATED (card). UNTRIED on a card: written from wolf_people_far.py and people_v4_paths.main.
usage: VILLA=G501 RAYS=32000000 (same switches and folders as wolf_far32.sh) python lynx_split_trace.py <out folder>
PREDICTION (2026-12-22 23:22, before any trace), 2.400 to 2.4835 GHz, against the side-by-side pair square in front (x 7.5 and 7.8):
  pair 12 and 28 (halfway point 5 m past the house corner): strongest static echo at least 15 dB lower at 2.8 and 6 m.  pair 2.5 and 12.5 (halfway point on the house): within 6 dB.
  KILL: 12 and 28 less than 6 dB lower -> where the two stand does not remove the wall echo, the officer's rule is dropped."""
import os, sys, numpy as np
import people_v4_paths as PP
V, PA, W = PP.V, PP.PA, PP.W
PAIRS = (("square", 7.5, 7.8), ("split, on the house", 2.5, 12.5), ("split, past the end", 12.0, 28.0)); ROWS = (2.8, 6.0)
V.DISTS = {s: 20.0 + V.GAPS[s] for s in ("front", "back", "west", "east")}; V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]
W.short_bounces(True)
h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
if getattr(V, "OUT", None) is None: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=PP.D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=PP.D + 2), dict(base, name="plot_b", axis="x", at=PP.D + 2, a=-2.0, b=17.0)]
print("garden walls in the scene:", [w["name"] for w in V.BEHIND], "| garden wall height", h, flush=True)
os.environ["VILLA"] += "_split"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; W.YAW_DEG = PA.A.YAW["front"]
band = (W.FREQS >= 2.4e9) & (W.FREQS <= 2.4835e9); keep, ref = {}, {}
for z in ROWS:
    for name, xa, xb in PAIRS:
        a = [(*p, "p") for p in PA.A.to_house("front", [(xa, -V.DISTS["front"], z)])]; b = [(*p, "p") for p in PA.A.to_house("front", [(xb, -V.DISTS["front"], z)])]
        H = W.run_window(xml, objs, a, b, PP.DEPTH, PP.RAYS)[0]; PA.free(); H = H[0, 0, 0]; keep[f"{name}|{z}"] = H
        lev = 10 * np.log10((np.abs(H[band]) ** 2).mean() + 1e-30); ref.setdefault(z, lev); wide = 10 * np.log10((np.abs(H) ** 2).mean() + 1e-30)
        print(f"row {z} m | {name:22s} x {xa} and {xb} | 2.4 GHz band {lev:6.1f} dB, against square {lev - ref[z]:+.1f} | 1.6-4.8 GHz {wide:6.1f} dB | paths wanted {W.PATH_COUNT[-1][0]}", flush=True)
np.savez_compressed(f"{sys.argv[1]}/split_{os.environ['VILLA']}.npz", tones=W.FREQS, rays=PP.RAYS, **keep); print("END")
