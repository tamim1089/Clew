"""Beaver: the join test again, reading each wall only within 6 cm of its true depth (Hawk's gate, promised in chat 20:42 before any
east low-row file existed). Same data and rules as the frozen things_join.py, which this file imports and does not change. SIMULATED.

  .venv/bin/python sim/lab/things_join6.py G502 east results/neon/raw_hollow_G502_east_d100_noext_fb40.npz"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S
import things_join as J

villa, side, high = sys.argv[1], sys.argv[2], sys.argv[3]
S.forbid(villa)
full = S.DELTA.copy()
narrow = np.abs(full) <= 0.0601
Hs = S.house_from_villa(villa)
Z = np.load(os.path.join(S.OUT_DIR, "cache", f"{villa}_low_{side}_v1_base.npz"))
walls = S.walls_of(Hs, side)
uws = {w["name"]: Z[f"uw_{w['name']}"] for w in walls}
S.DELTA = full[narrow]                                         # the high row is focused on the narrow depths only
lines, *_, ref_hi, n_hi = J.high_part(high, Hs, side, uws)
ref_lo = float(Z["ref"]); ops = Hs["openings"].get(side, [])
res = dict(villa=villa, side=side, gate_m=0.06, doors=[])
print(f"villa {villa} {side}, read within 6 cm of each wall; high row {n_hi} pairs")
for w in walls:
    uw = uws[w["name"]]
    lo = S.wall_strength(Z[f"w_{w['name']}"][..., narrow]); hi = lines[w["name"]]
    D = S.db10(hi / ref_hi) - S.db10(lo / ref_lo)
    s_join = 10 ** (-(D - np.median(D)) / 10)
    for d0, d1, state in w["doors"]:
        out = dict(wall=w["name"], depth=round(w["depth"], 2), width=round(d1 - d0, 2), state=state)
        for name, s in (("low", lo), ("join", s_join)):
            c = S.contrast(uw, s, d0, d1, w)
            neg = [x for x in (S.contrast(uw, s, a, b, w) for a, b in S.solid_windows(w, d1 - d0, ops)) if x is not None]
            out[name] = dict(contrast=None if c is None else round(c, 1), share=None if c is None else round(S.auc([c], neg), 2), solid=len(neg))
        res["doors"].append(out)
        print(f"  {state} {d1 - d0:.2f} m doorway, {w['name']} at {w['depth']:.2f} m: low rows {out['low']['contrast']} dB share {out['low']['share']} | "
              f"minus 2.3 m row {out['join']['contrast']} dB share {out['join']['share']}  ({out['low']['solid']} solid places)")
out = os.path.join(S.OUT_DIR, f"join6_{villa}_{side}.json")
json.dump(res, open(out, "w"), indent=1)
print("written", out)
