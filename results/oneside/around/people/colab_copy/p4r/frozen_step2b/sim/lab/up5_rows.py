"""Antenna height upstairs (simulated): the up4 rule on cached practice villas with the scans at 3.85/4.15 m added (all), instead of (foot) or left out (up) next to those at 5.5 to 6.3 m. Background from the other villas.
Usage: VILLA=G41 HARD=1 python up5_rows.py <cache folder> <share_foot folder> <soft> <tx,ty> ...   one JSON line per set and threshold"""
import sys, os, json, numpy as np, up4 as U, up4_things as UT
L, P, H3 = U.L, U.P, U.H3; F, SF, soft = sys.argv[1:4]; v = os.environ["VILLA"]; Z = np.load(f"{F}/{v}.npz"); L.H = H3; U.setup(); D0 = {k: Z[f"new|plan|{k}"] for k in ("street", "x", "y")}; have = {f[:-4].split("_")[0] for f in os.listdir(SF)}
G = {"up": {}, "foot": {}}; SH = {"up": {}, "foot": {}}
for s in ("west", "east", "back"):
    G["up"][s] = {float(k.split("|")[2]): np.unpackbits(Z[k])[:np.prod(Z[k + "|n"])].reshape(Z[k + "|n"]).astype(bool) for k in Z.files if k.startswith(f"new|{s}|") and not k.endswith("|n")}
    G["foot"][s] = {round(float(a), 2): np.asarray(g) > 0 for a, g in UT.grids(soft, s, D0).items()}
    for n, f in (("up", F + "/share"), ("foot", SF)):
        with np.load(f"{f}/{v}_{s}.npz") as z: SH[n][s] = {k: z[k] for k in z.files}
T = {"up": U.table(F + "/share", skip=v), "foot": U.table(SF, skip=v)}
for name, use in (("up", ("up",)), ("foot", ("foot",)), ("all", ("up", "foot"))):
    g = {s: {a: q for n in use for a, q in G[n][s].items()} for s in ("west", "east", "back")}; sh = {s: {k: q for n in use for k, q in SH[n][s].items()} for s in g}; tab = {k: q for n in use for k, q in T[n].items()}
    L.hits = lambda folder, s, floor=0, D0=None: g.get(s) or None; E = U.evid("x", tab, sh, None, 1)
    for t in sys.argv[4:]: tx, ty = map(float, t.split(",")); print(U.line(U.plan(E, D0, tx, ty, 7), rule=f"{name} {t}"), flush=True)
