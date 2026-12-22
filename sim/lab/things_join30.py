"""Beaver: the join test read within 0.3 m of each wall (promised in paper.md before any G503 low-row result, because Badger
found the strongest G503 block echo 0.25 m behind the plan). Same data and rule as the frozen things_join.py, which this
imports and does not change. Also prints the 2.3 m row alone at each doorway, for Mole. SIMULATED.

  things_score.py images G503 --sides west,east      (first, builds the low-row cache)
  things_join30.py G503 west results/neon/raw_hollow_G503_west_d100_noext_fb40.npz

Written and hashed before the first G503 join run."""
import os, sys, json, hashlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S
import things_join as J

villa, side, high = sys.argv[1], sys.argv[2], sys.argv[3]
S.forbid(villa)
full = np.arange(-0.30, 0.301, 0.02)
near = np.abs(full) <= 0.1001                                   # the frozen gate, inside the wide one
Hs = S.house_from_villa(villa)
cpath = os.path.join(S.OUT_DIR, "cache", f"{villa}_low_{side}_v1_base.npz")
Z = np.load(cpath)
walls = S.walls_of(Hs, side)
uws = {w["name"]: Z[f"uw_{w['name']}"] for w in walls}

# low rows: refocus the wall lines on the wide depths, with the same noise seed as the cache
seed = int(hashlib.sha1(f"{side}v1_base{False}".encode()).hexdigest()[:8], 16)
q = S.load(str(Z["src"]), seed)
P, dL, f0 = S.compress(q["H"], q["f"])
G = S.groups(q["tx"], q["rx"])
low = {}
for w in walls:
    uw = uws[w["name"]]
    val = np.zeros((2, 3, len(uw), len(full)), np.complex64)
    for g in (0, 1):
        dd, zz = np.meshgrid(w["depth"] + full, S.ZWALL[g], indexing="ij")
        for i, u in enumerate(uw):
            v = S.focus_column([P], dL, f0, q["tx"], q["rx"], q["a"], u, dd.ravel(), zz.ravel(), G[g])[0]
            val[g, :, i] = v.reshape(len(full), 3).T
    low[w["name"]] = val
    a, b = S.db10(S.wall_strength(val[..., near])), S.db10(S.wall_strength(Z[f"w_{w['name']}"]))
    print(f"self-check {w['name']:12s}: largest gap to the frozen cache {np.max(np.abs(a - b)):.2f} dB")

S.DELTA = full                                                  # the high row is focused on the same wide depths
lines, *_, ref_hi, n_hi = J.high_part(high, Hs, side, uws)
ref_lo = float(Z["ref"]); ops = Hs["openings"].get(side, [])
res = dict(villa=villa, side=side, gate_m=0.3, doors=[], walls={})
print(f"villa {villa} {side}, read within 0.3 m of each wall; high row {n_hi} pairs")
for w in walls:
    uw = uws[w["name"]]
    lo = S.wall_strength(low[w["name"]]); hi = lines[w["name"]]
    D = S.db10(hi / ref_hi) - S.db10(lo / ref_lo)
    solid = (uw >= w["a"] + 0.2) & (uw <= w["b"] - 0.2)
    for d0, d1, _ in w["doors"]:
        solid &= ~((uw > d0 - 0.3) & (uw < d1 + 0.3))
    for o0, o1 in ops:
        solid &= ~((uw > o0 - 0.2) & (uw < o1 + 0.2))
    keep6 = float(np.mean(np.abs(D[solid] - np.median(D[solid])) <= 6)) if solid.any() else None
    res["walls"][w["name"]] = dict(depth=round(w["depth"], 2), within6_join=keep6)
    print(f"  plain wall {w['name']:12s} at {w['depth']:5.2f} m: within 6 dB of its median {keep6}")
    s_join = 10 ** (-(D - np.median(D)) / 10)
    for d0, d1, state in w["doors"]:
        out = dict(wall=w["name"], depth=round(w["depth"], 2), width=round(d1 - d0, 2), state=state)
        for name, s in (("low", lo), ("high", hi), ("join", s_join)):
            c = S.contrast(uw, s, d0, d1, w)
            neg = [x for x in (S.contrast(uw, s, a, b, w) for a, b in S.solid_windows(w, d1 - d0, ops)) if x is not None]
            out[name] = dict(contrast=None if c is None else round(c, 1), share=None if c is None else round(S.auc([c], neg), 2), solid=len(neg))
        res["doors"].append(out)
        print(f"  {state} {d1 - d0:.2f} m doorway {w['name']:12s}: low {out['low']['contrast']} dB share {out['low']['share']} | "
              f"2.3 m {out['high']['contrast']} dB share {out['high']['share']} | join {out['join']['contrast']} dB share {out['join']['share']} ({out['low']['solid']} solid)")
out = os.path.join(S.OUT_DIR, f"join30_{villa}_{side}.json")
json.dump(res, open(out, "w"), indent=1)
print("written", out)
