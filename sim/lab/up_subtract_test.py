"""Does a wall come out after up_subtract.py took the neighbour's copy away? Level of a wall-like echo (outer wall echo moved to a depth, summed over 2 m of walk, all bands and heights) in dB under the outer wall, before and after. Real walls from the plan and made-up walls. Simulated."""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from up_subtract import *
W, Dp = 15., V.OUT["depth"]; WIN = float(os.environ.get("WIN", 0)); ORD = {"1": 1, "n": 0}.get(os.environ.get("ORD", ""), None)
def match(S, x, d, F, T, depths, half=1.):
    """T: tones of the outer wall echo per height, place"""
    u = np.hanning(len(F) + 2)[1:-1][:, None]; u = 1 / np.maximum(u, .1); T = T * u                      # band edges lifted again, else ghosts every 19 cm
    G = u * spec(S, d, F) if S.shape[-2] == len(d) else S; w = np.clip(1 - np.abs(x[:, None] - x) / half, 0, None); out = []
    for e in depths: n = (T.conj() * np.exp(4j * np.pi * F * e / C0) * G).sum((-1, -2)); out.append(np.abs(w @ n.T).sum(1) / (w @ (np.abs(T) ** 2).sum((-1, -2)).T).sum(1))
    return 20 * np.log10(np.array(out).T + 1e-9)
def cut(S, d, D, h=.45): k = np.abs(d - D) < h; return S[..., k, :], d[k]
if __name__ == "__main__":
    for side in ("back", "east"):
        S, x, d, f, a = load(side); F = tones(f); nb = V.OUT["neighbours"][side]; n = nb["d"]; g = np.abs(d) < .3; T = spec(S[:, :, g], d[g], F); L = W if side == "back" else Dp
        ax = "x" if side == "back" else "y"; pos = (lambda q: Dp - q) if side == "back" else (lambda q: W - q); real = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]
        inn = (x > .8) & (x < L - .8) & (x > nb["a"] + .5) & (x < nb["b"] - .5)
        for nm, D, o in (("d-a", n - a, 2), ("d", n, 3)):
            od = [1, o] if ORD is None else (1 if ORD == 1 else o); near = [w for w in real if abs(pos(w["at"]) + .14 - D) < .6]; has = np.zeros(len(x), bool)
            for w in near: has |= (x > w["a"] - .3) & (x < w["b"] + .3)
            E = np.round(np.arange(-.3, .31, .02), 2); Y = S - subtract(S, x, d, f, D, od, WIN, (0,)); b0 = match(*(lambda q: (q[0], x, q[1]))(cut(S, d, D)), F, T, D + E); b1 = match(*(lambda q: (q[0], x, q[1]))(cut(Y, d, D)), F, T, D + E); free = inn & ~has
            print(f"\n{side} copy {nm} at {D:.2f} m, {free.sum()} wall-free places, {(inn & has).sum()} with a wall near: {[(w['name'], round(pos(w['at']) + .14 - D, 2)) for w in near]}")
            print("  offset cm      ", *(f"{int(round(100 * e)):4d}" for e in E[::2])); show = lambda t, q: print(f"  {t:15s}", *(f"{v:4.0f}" for v in q[::2]))
            show("before, free", np.median(b0[free], 0)); show("after, free", np.median(b1[free], 0)); show("after, free 95%", np.percentile(b1[free], 95, 0))
            if (inn & has).any(): show("after, wall", np.median(b1[inn & has], 0)); show("before, wall", np.median(b0[inn & has], 0))
            tilt = 10 ** (-3.5 * (F - 3.2e9) / 1.6e9 / 20 )                                                       # two passes through the outer wall
            for amp in (-50, -56, -62):                                                                      # made-up wall over the middle half or the whole side
                for cover, m in (("half", (x > L * .25) & (x < L * .75)), ("whole", x > 0)):
                    r = []
                    for e in (-.2, -.1, -.06, -.02, 0, .02, .06, .1, .2):
                        add = pic(T * tilt * np.exp(-4j * np.pi * F * (D + e) / C0), d, F) * 10 ** (amp / 20) * m[:, None, None]; Z = S + add; Z = Z - subtract(Z, x, d, f, D, od, WIN, (0,)); c = match(*(lambda q: (q[0], x, q[1]))(cut(Z, d, D)), F, T, D + E); j = np.argmin(abs(E - e)); p = free & m & (np.abs(x - L / 2) < (L * .25 - .5 if cover == "half" else 99)); r.append((np.median(c[p, j]), (c[p][:, max(0, j - 1):j + 2].max(1) > np.percentile(b1[free], 95, 0)[max(0, j - 1):j + 2].max()).mean()))
                    print(f"  made-up {amp} dB, {cover:5s}, at -20 -10 -6 -2 0 2 6 10 20 cm: level", *(f"{v[0]:.0f}" for v in r), "| share over the 95 % line", *(f"{v[1]:.2f}" for v in r))
