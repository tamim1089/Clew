"""Variants of the upstairs rule on cached practice villas, background always from the other villas (simulated). Usage: VILLA=G41 HARD=1 python up4_tune.py <cache folder> <variant ...>    a variant is tx,ty,reach[,old|trips|new][,spread of the shared-echo check, -1 = off]"""
import sys, os, numpy as np, up4 as U
L, P, H3 = U.L, U.P, U.H3; F, v = sys.argv[1], os.environ["VILLA"]; Z = np.load(f"{F}/{v}.npz"); TR, GP = L.TRIPS, P.GAP; SH = {}
def hits(folder, s, floor=0, D0=None): return {float(k.split("|")[2]): np.unpackbits(Z[k])[:np.prod(Z[k + "|n"])].reshape(Z[k + "|n"]).astype(bool) for k in Z.files if k.startswith(f"{folder}|{s}|") and not k.endswith("|n")} or None
L.hits = hits; L.H = H3; TB = U.table(F + "/share", skip=v); L.TAB = U.Tab(TB); cache = {}
for s in ("west", "east", "back"): z = np.load(f"{F}/share/{v}_{s}.npz"); SH[s] = {k: z[k] for k in z.files}
for spec in sys.argv[2:]:
    q = spec.split(","); tx, ty, r = map(float, q[:3]); mode = q[3] if len(q) > 3 else "new"; sp = int(q[4]) if len(q) > 4 else 1; tag = "new" if mode == "new" else "old"
    L.TRIPS = TR if mode == "old" else []; P.GAP = GP if tag == "old" else 99.0
    if (tag, sp) not in cache: cache[tag, sp] = ({k: Z[f"{tag}|plan|{k}"] for k in ("street", "x", "y")}, U.evid(tag, TB, SH, None, sp))
    U.BANDEV = float(q[5]) if len(q) > 5 else 0; U.TWIN = float(q[6]) if len(q) > 6 else 0; D0, E = cache[tag, sp]; print(U.line(U.plan(E, D0, tx, ty, r), rule=spec), flush=True)
