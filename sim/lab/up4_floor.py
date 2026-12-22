"""Does an upstairs line reach the floor? floor_check.py one floor up, on the soft maps of the scans at 3.85 and 4.15 m (simulated).
Usage: VILLA=G41 HARD=1 python up4_floor.py <cache folder> <soft>     every line of the up4 rule: axis, place, length, evidence, foot score, wall or not (the last column only for judging)"""
import sys, os, numpy as np
import up4_things as UT, up4 as U
import floor_check as FC
L, P, H3 = U.L, U.P, U.H3; L.H = H3; F, soft = sys.argv[1:3]; v = os.environ["VILLA"]; Z = np.load(f"{F}/{v}.npz"); U.setup()
L.hits = lambda folder, s, floor=0, D0=None: {float(k.split("|")[2]): np.unpackbits(Z[k])[:np.prod(Z[k + "|n"])].reshape(Z[k + "|n"]).astype(bool) for k in Z.files if k.startswith(f"new|{s}|") and not k.endswith("|n")} or None
SH = {}
for s in ("west", "east", "back"): z = np.load(f"{F}/share/{v}_{s}.npz"); SH[s] = {k: z[k] for k in z.files}
D0 = {k: Z[f"new|plan|{k}"] for k in ("street", "x", "y")}; E = U.evid("new", U.table(F + "/share", skip=v), SH, None, 2); G = {s: UT.grids(soft, s, D0) for s in ("west", "east", "back")}
W = [w for w in H3.V.WALLS if w["name"].startswith("f_")]
for ax, (p, q), th, use in (("x", ("front", "back"), 300, ("back",)), ("y", ("west", "east"), 200, ("west", "east"))):
    for t, j, a, b in U.lines4({s: E[s] for s in use}, p, q, D0, th, 7):
        at = (j + .5) * .05; f = FC.foot_score([at, a * .1, b * .1, 0], ax, G); real = sum(max(0, min(b * .1, w["b"]) - max(a * .1, w["a"])) for w in W if w["axis"] == ax and abs(w["at"] - at) < .15) > .05 * (b - a)
        print("simulated", v, ax, f"at {at:.2f} from {a * .1:.1f} to {b * .1:.1f} evidence {t:.0f} foot {f if f is None else round(f, 2)}", "wall" if real else "wrong", flush=True)
