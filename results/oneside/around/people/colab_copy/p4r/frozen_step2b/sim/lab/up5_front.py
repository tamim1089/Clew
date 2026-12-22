"""The street-side scan upstairs as a fourth voice for the walls that face the street (simulated). up4 on cached villas, with what the other sides share counted as outside echo for the street side too.
Usage: VILLA=G41 HARD=1 python up5_front.py <cache folder> <tx,ty,least front> ...    also with the 3.85/4.15 m rows of west, east and back when FOOTDIR (share_foot folder) and SOFT are set"""
import sys, os, numpy as np, up4 as U, up4_things as UT
L, P, H3 = U.L, U.P, U.H3; F = sys.argv[1]; v = os.environ["VILLA"]; Z = np.load(f"{F}/{v}.npz"); L.H = H3; U.setup(); D0 = {k: Z[f"new|plan|{k}"] for k in ("street", "x", "y")}; S4 = ("west", "east", "back", "front"); SF = os.environ.get("FOOTDIR")
G, SH = {}, {}
for s in S4:
    G[s] = {float(k.split("|")[2]): np.unpackbits(Z[k])[:np.prod(Z[k + "|n"])].reshape(Z[k + "|n"]).astype(bool) for k in Z.files if k.startswith(f"new|{s}|") and not k.endswith("|n")}
    if os.path.exists(f"{F}/share/{v}_{s}.npz"):
        with np.load(f"{F}/share/{v}_{s}.npz") as z: SH[s] = {k: z[k] for k in z.files}
T = U.table(F + "/share", skip=v)
if SF:
    T.update(U.table(SF, skip=v))
    for s in S4[:3]:
        G[s].update({round(float(a), 2): np.asarray(g) > 0 for a, g in UT.grids(os.environ["SOFT"], s, D0).items()})
        with np.load(f"{SF}/{v}_{s}.npz") as z: SH[s].update({k: z[k] for k in z.files})
if not G["front"]: sys.exit(f"{v} no street map upstairs")
L.hits = lambda folder, s, floor=0, D0=None: G.get(s) or None; E = U.evid("x", T, SH, None, 1); o = [t for t in S4[:3]]; c = {}
for a in SH["front"]: c[a] = np.median([np.max([np.roll(np.pad(SH[t][a][:220].astype(float), (0, max(0, 220 - len(SH[t][a])))), k) for k in (-1, 0, 1)], 0) for t in o], 0)      # at least two of the other three sides hear it at the same depth
L.TAB = U.Tab({a: np.maximum(T[a], c.get(a, 0)) for a in T}); E["front"] = L.evidence("x", "front", 1, None)


def plan(tx, ty, tb, reach=7, front=True):
    D = dict(D0)
    for ax, (p, q), th, use in (("x", ("front", "back"), tx, ("front", "back") if front else ("back",)), ("y", ("west", "east"), ty, ("west", "east"))):
        dep = U.A.DEPTH if ax == "x" else U.A.W; m = L.marks(U.twins(U.lines4({s: E.get(s) for s in use}, p, q, D0, th, reach))); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m; D[ax] = P.merge([D0[ax], m])
    return D


for t in sys.argv[2:]:
    tx, ty = map(float, t.split(",")[:2]); print(U.line(plan(tx, ty, 0, front=False), rule=f"without {t}")); print(U.line(plan(tx, ty, 0), rule=f"street {t}"), flush=True)
