"""wall_pieces.py with the front scan added (<villa>_boom.npz, units over the garden wall, 2.0/2.3 m row). Rule and settings unchanged (chosen on G501 without a front scan). LOSS KNOWN. Simulated.
PREDICTION 13:45, before the first run, floor -70 dB: G502 shown 0.45 (was 0.22), wrong 0.40 (was 0.67). Then G504 once as a check: shown 0.40, wrong 0.40.
Usage: python sim/lab/wall_pieces_front.py maps | run <villa>"""
import os, sys, pickle; sys.path[:0] = ["sim", "sim/lab"]; v = sys.argv[2] if len(sys.argv) > 2 else os.environ["VILLA"]; PD = "results/oneside/around/profile/rule/"
if sys.argv[1] == "maps":
    s = open("sim/lab/wall_rule_maps.py").read()
    for a, b in (('for side in ("west", "east", "back"):', 'for side in ("west", "east", "back", "front"):'), ("back=lambda q: Dp - q)", "back=lambda q: Dp - q, front=lambda q: q)"), ('{v}_{side}.npz"', "{v}_{dict(front='boom').get(side, side)}.npz\""), ('L = 15. if side == "back" else Dp', 'L = 15. if side in ("back", "front") else Dp'), ('if w["name"] == side)', 'if w["name"] == dict(front="facade").get(side, side))'), ('("x" if side == "back" else "y")', '("x" if side in ("back", "front") else "y")'), ('Dp if side == "back" else 15.', 'Dp if side in ("back", "front") else 15.'), ("profile/rule/{v}.pkl", "profile/rule/{v}_f.pkl")): assert s.count(a) >= 1, a; s = s.replace(a, b)
    exec(compile(s, "maps", "exec")); sys.exit()
import json, numpy as np, wall_pieces as P, tidy as Y
P.AX = dict(y=("west", "east"), x=("back", "front"))
def load(v, swap=False):
    B = pickle.load(open(f"{PD}{v}_f.pkl", "rb")); E = B.pop("truth")["E"]; T = json.load(open(f"{PD}{v}_truth.json")) if os.path.exists(f"{PD}{v}_truth.json") else truth(v); H = dict(K=E[0], TI=E[1] - E[0], D=B["back"]["ext"], T=T, v=v, S={}); assert np.allclose(B["back"]["x"], B["front"]["x"]) and np.allclose(B["west"]["x"], B["east"]["x"])
    for s, b in B.items(): M = b["M"]; m = np.max([np.roll(M, k, 1) for k in range(-5, 6)], 0); H["S"][s] = dict(m=m, ref=np.median(m[b["plain"]], 0), G=b["G"], x=b["x"], plain=b["plain"], a=b["a"], near0=(s in ("west", "front")) ^ swap, ext=b["ext"])
    return H
def truth(v): raise SystemExit(f"no truth file for {v}")
B, T, LEN, Q = json.load(open(PD + "pieces_setting.json")); print(f"{v}, LOSS KNOWN, front added. B {B} T {T} LEN {LEN} Q {Q}")
for FL in (-70., -80.):
    H = load(v); w = P.draw(H, FL, B, T, LEN, Q); print(f"floor {FL:.0f} dB"); P.show("rule", w, H["T"])
    for a in "xy": print("     axis", a, "; ".join(f"at {r[0]:.2f} from {r[1]:.1f} to {r[2]:.1f}" + ("" if P.right(a, r, H["T"]) else " WRONG") for r in w[a]))
    for a in "xy": q = {k: w[k] if k == a else [] for k in "xy"}; t = {k: H["T"][k] if k == a else [] for k in "xy"}; P.show(f"only walls along {'the front' if a == 'x' else 'the sides'}", q, t)
    h = load(v, True); c = P.draw(h, FL, B, T, LEN, Q); s = Y.score(c, P.add(P.mirror(h["T"], h), h["T"])); print(f"  sides swapped: clutter alone {s[3]:.1f} of {s[2]:.1f} m drawn")
