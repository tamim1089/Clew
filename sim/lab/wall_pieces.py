"""Inner walls as whole pieces, 2.5 to 8 m long, from the level maps of wall_rule_maps.py. LOSS KNOWN: the strength of a first wall (K) and the loss of an inner wall come from the villa; everything else from the maps. Ground floor, 2.0/2.3 m row, west, east, back (no front scan home). Simulated.
place: + one side hears an echo within B dB of what a wall there gives, over the floor, T dB over the usual level of that depth; - a side should hear a wall 3 dB over the floor and hears over B dB less; else 0 (windows, outside doors, too loud, under the floor)
piece: at one place in the plan, + at both ends, no gap over 1.0 m of places that can tell (-) or 2.5 m of unknown ones, share of + among + and - at least Q, + metres at least half the length, length at least LEN. Nearest to any side first; walls drawn count as walls in front.
Usage: python sim/lab/wall_pieces.py tune | run <villa> ... """
import os, sys, json, pickle, itertools; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, tidy as Y
DO, DI, W = .155, .09, 15.; AX = dict(y=("west", "east"), x=("back",)); PDIR = "results/oneside/around/profile/rule/"; ST = .05
def load(v, swap=False):
    B = pickle.load(open(f"{PDIR}{v}.pkl", "rb")); E = B.pop("truth")["E"]; T = json.load(open(f"{PDIR}{v}_truth.json")); D = B["back"]["ext"]; H = dict(K=E[0], TI=E[1] - E[0], D=D, T=T, v=v, S={})
    for s, b in B.items():
        w = int(round(.1 / .02)); M = b["M"]; m = np.max([np.roll(M, k, 1) for k in range(-w, w + 1)], 0); near0 = (s == "west") ^ swap
        H["S"][s] = dict(m=m, ref=np.median(m[b["plain"]], 0), G=b["G"], x=b["x"], plain=b["plain"], a=b["a"], near0=near0, ext=b["ext"])
    return H
own = lambda s, at: at if s["near0"] else s["ext"] - at
def state(H, s, ax, at, walls, FL, B, T):
    """+1, -1, 0 for every place of side s, for a wall at `at`"""
    p = own(s, at); x = s["x"]; k = np.zeros(len(x), int)
    for r in walls[ax]:
        if own(s, r[0]) < p - .3: k += (x > r[1]) & (x < r[2])
    D = p + DO + DI * k; j = np.round((D - s["G"][0]) / .02).astype(int); ok = s["plain"] & (j > 0) & (j < len(s["G"]) - 1); j = np.clip(j, 0, len(s["G"]) - 1); L = s["m"][np.arange(len(x)), j]; e = H["K"] + H["TI"] * k - 20 * np.log10((s["a"] + p) / s["a"]); r = np.zeros(len(x), int)
    r[ok & (e > FL + 3) & (L < e - B)] = -1; r[ok & (L > FL) & (abs(L - e) <= B) & (L - np.maximum(s["ref"][j], FL) >= T)] = 1; return r
def pieces(c, x, LEN, Q):
    """longest pieces of one line: [(from, to, score)]"""
    P = np.flatnonzero(c == 1); out = []
    if len(P) < 2: return out
    groups = [[P[0]]]
    for a, b in zip(P[:-1], P[1:]):
        g = c[a + 1:b]
        if (g == -1).sum() > 10 or len(g) > 25: groups.append([])
        groups[-1].append(b)
    for g in groups:
        while len(g) > 1:                                      # weak ends are cut off until the share is right
            q = c[g[0]:g[-1] + 1]; n = (q == 1).sum(); good = n >= Q * (n + (q == -1).sum()) and n >= .5 * len(q)
            if x[g[-1]] - x[g[0]] + .1 < LEN: break
            if good: out.append((x[g[0]] - .05, x[g[-1]] + .05, n - (q == -1).sum())); break
            ga, gb = g[1] - g[0], g[-1] - g[-2]; g = g[1:] if ga >= gb else g[:-1]
    return out
def draw(H, FL=-70., B=6., T=3., LEN=2.5, Q=.7):
    walls = dict(x=[], y=[])
    for ax in "yx":
        ext = W if ax == "y" else H["D"]; S = [H["S"][s] for s in AX[ax]]; A = np.arange(.6, ext - .55, ST)
        for _ in range(25):
            C = []
            for at in A:
                r = np.array([state(H, s, ax, at, walls, FL, B, T) for s in S]); c = np.where((r == 1).any(0), 1, np.where((r == -1).any(0), -1, 0))
                for a, b, n in pieces(c, S[0]["x"], LEN, Q):
                    if any(abs(w[0] - at) < .45 and min(b, w[2]) - max(a, w[1]) > .3 for w in walls[ax]): continue
                    C.append((at, a, b, n))
            if not C: break
            dep = [min(own(s, c[0]) for s in S) for c in C]; i = int(np.argmin(dep)); near = [c for c in C if abs(c[0] - C[i][0]) <= .3 and min(c[2], C[i][2]) > max(c[1], C[i][1])]; walls[ax].append(list(max(near, key=lambda c: c[3])))
    return walls
def mirror(T, H): return dict(y=[[W - t, s] for t, s in T["y"]], x=[[H["D"] - t, s] for t, s in T["x"]])
def add(*T): return {a: sum((list(t[a]) for t in T), []) for a in "xy"}
def show(n, w, T): s = Y.score(w, T); print(f"  {n:34s} shown {s[0]:4.1f} of {s[1]:.1f} m ({s[0] / s[1]:.2f}), wrong {s[3]:4.1f} of {s[2]:4.1f} m drawn ({s[3] / max(s[2], 1e-9):.2f})", flush=True); return s
def right(a, r, T): q = dict(x=[], y=[]); q[a] = [r]; s = Y.score(q, T); return s[3] < .5 * s[2]
if __name__ == "__main__":
    SET = PDIR + "pieces_setting.json"
    if sys.argv[1] == "tune":
        H = load("G501"); R = []
        for B, T, LEN, Q in itertools.product((4., 6.), (0., 3., 6.), (1.5, 2., 2.5, 3.), (.5, .7, .85)): s = Y.score(draw(H, -70., B, T, LEN, Q), H["T"]); R.append((s[0] - s[3], B, T, LEN, Q, *s))
        R.sort(key=lambda r: -r[0]); [print("  B %.0f T %.0f LEN %.1f Q %.2f: shown %.1f of %.1f, drawn %.1f, wrong %.1f" % r[1:]) for r in R[:12]]; json.dump(R[0][1:5], open(SET, "w")); print("chosen", R[0][1:5])
    else:
        B, T, LEN, Q = json.load(open(SET)); print(f"LOSS KNOWN. B {B} T {T} LEN {LEN} Q {Q}")
        for v in sys.argv[2:]:
            for FL in (-70., -80.):
                print(f"{v} floor {FL:.0f} dB"); H = load(v); w = draw(H, FL, B, T, LEN, Q); show("rule", w, H["T"])
                for a in "xy": print("     axis", a, "; ".join(f"at {r[0]:.2f} from {r[1]:.1f} to {r[2]:.1f}" + ("" if right(a, r, H["T"]) else " WRONG") for r in w[a]))
                h = load(v, True); c = draw(h, FL, B, T, LEN, Q); show("sides swapped, against the walls", c, h["T"]); s = Y.score(c, add(mirror(h["T"], h), h["T"])); print(f"  {'':34s} fits neither walls nor mirrored walls (clutter alone): {s[3]:.1f} of {s[2]:.1f} m")
