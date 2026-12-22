"""Does an echo have to be heard BOTH below and above the garden wall? Copies of the garden wall reach only antennas under its top, copies of a neighbour only antennas over it (picture level_edges_G502.png). An inner wall runs from floor to ceiling and stands at the same depth for all.
No zero level, no truth in the rule: level under the middle of the plain outer wall, plus the loss by distance 20 log((a + D) / a), nothing taken out of the scans. Along the wall: middle value over 1.5 m. A line is drawn at every place where the level is a peak in depth and over the limit.
'both' = the weaker of two rows, each taken as its best within 0.10 m of the depth. 'either' = the stronger. Score, each side by itself: shown = metres of true wall facing the side with a drawn line within 0.20 m of where it must appear; wrong = share of drawn metres with no true wall within 0.30 m. Written before the first run.
PREDICTION on G502, wrong share 0.20: best single row 0.10 shown, foot and 2.9/3.2 both 0.25. GO ON if 'both' shows at least twice as much as the best single row at 0.20 wrong. CONTROL: true walls moved by 1.5 to 4 m in depth, must show little.
Usage: VILLA=G502 python sim/lab/both_rows.py"""
import os, sys; os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V; from scipy.ndimage import median_filter, maximum_filter1d
from garden_sub import *; from up_subtract_test import match
v = os.environ["VILLA"]; Dp = V.OUT["depth"]; SIDES = ("west", "east", "back", "front"); DG = .03; dO, dI = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1), .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
UN = {s: [] for s in SIDES}
for u in V.FURNITURE:
    if u["cls"] == "unit": b = u["box"]; k = "front" if b[2] < 0 else "back" if b[3] > Dp else "west" if b[0] < 0 else "east"; UN[k].append((b[0], b[1]) if k in ("front", "back") else (b[2], b[3]))
def level(side, row):
    q = np.load(f"results/oneside/around/profile/{v}_{side + 'foot' if row == 'foot' else dict(front='boom').get(side, side)}.npz"); z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]); L = 15. if side in ("back", "front") else Dp; lo = z.max(1) < 1 if row == "foot" else (z.max(1) < 2.5 if row == "main" else z.min(1) > 2.5); S = q["S"][lo].astype(complex); z = z[lo]; F = tones(f)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); wi = [u for u in o["windows"] if u[2] - .2 < z.max() and u[3] + .2 > z.min()]; ins = (x > .6) & (x < L - .6); plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5); tell = ins & ~near(x, o["doors"], .3)
    if row == "foot": tell &= ~near(x, UN[side], .3) & (x > 1.2) & (x < L - 1.2)
    T0 = outer(S, d, F)[:, plain]; T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]; T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape)); G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
    M = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25]) for i in range(0, len(G), 25) for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1); M = M + 20 * np.log10((a + G) / a)[None]; M[~tell] = np.nan; M = np.stack([np.nanmedian(M[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any() else np.full(len(G), np.nan) for i in range(len(x))]); M[~tell] = np.nan; return x, G, M, L
def truth(side, x):
    ax = "x" if side in ("back", "front") else "y"; FW = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; has = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) for w, p in FW]); P = np.array([p for w, p in FW]); order = np.array([(has & (P[:, None] < p - .02)).sum(0) for p in P]); return has, P[:, None] + dO + dI * order
def peaks(M):
    A = np.nan_to_num(M, nan=-999.); h = int(.25 / DG); return (A == maximum_filter1d(A, 2 * h + 1, axis=1)) & (A > -900)
def lines(M, pk, T, has, at, G, shift=0.):
    on = pk & (np.nan_to_num(M, nan=-999.) > T); i, j = np.nonzero(on); D = G[j]; tr = np.array([has[:, a] for a in i]).reshape(-1, len(has)); dist = np.where(tr, np.abs((at[:, i].T + shift) - D[:, None]), 9.).min(1) if len(i) else np.zeros(0)
    hit = np.array([[(np.abs(D[i == k] - (at[n, k] + shift)) <= .20).any() if has[n, k] and (i == k).any() else False for k in range(has.shape[1])] for n in range(len(has))]) if len(i) else np.zeros_like(has); return hit.sum() * .1, len(i) * .1, (dist > .30).sum() * .1
def sides(kind):
    out = []
    for s in SIDES:
        R = {r: LV[s, r][2] for r in ("foot", "main", "high")}; x, G = LV[s, "foot"][:2]; b = lambda A: maximum_filter1d(np.nan_to_num(A, nan=-999.), 2 * int(.10 / DG) + 1, axis=1); n = min(len(x), *(len(LV[s, r][0]) for r in R)); assert all(np.allclose(LV[s, r][0][:n], x[:n]) for r in R)
        if kind in R: M = R[kind]
        else: how, a, c = kind.split(); M = (np.minimum if how == "both" else np.maximum)(b(R[a][:n]), b(R[c][:n])); M = np.where(M < -900, np.nan, M); x = x[:n]
        # flat tops from the 0.10 m window: keep the middle by adding the mean of both rows as a tie break
        if kind not in R: M = M + 1e-3 * np.nan_to_num(R[a][:n] + R[c][:n], nan=-999.)
        out.append((M, peaks(M), *truth(s, x), G))
    return out
if __name__ == "__main__":
    LV = {(s, r): level(s, r) for s in SIDES for r in ("foot", "main", "high")}; tot = sum(truth(s, LV[s, "foot"][0])[0].sum() for s in SIDES) * .1; print(f"{v}: {tot:.1f} m of wall, each side counted. Shown at a wrong share of at most 0.50 / 0.20 / 0.10 / 0.05, best limit"); TT = np.arange(-70, -15, .5)
    for kind in ("foot", "main", "high", "either foot main", "either foot high", "both foot main", "both foot high", "both main high"):
        Q = sides(kind); C = {}
        for sh in (0., 1.5, 2.5, 4., -1.5): C[sh] = np.array([np.sum([lines(M, pk, T, has, at, G, sh) for M, pk, has, at, G in Q], 0) for T in TT])
        def best(A, w): sh, dr, wr = A.T; ok = (wr <= w * np.maximum(dr, 1e-9)) & (dr > 0); return (sh[ok].max() / tot) if ok.any() else 0.
        print(f"  {kind:17s} " + "  ".join(f"{best(C[0.], w):.2f}" for w in (.5, .2, .1, .05)) + "   | walls moved, 0.50 / 0.20: " + " ".join(f"{np.mean([best(C[s], w) for s in C if s]):.2f}" for w in (.5, .2)))
