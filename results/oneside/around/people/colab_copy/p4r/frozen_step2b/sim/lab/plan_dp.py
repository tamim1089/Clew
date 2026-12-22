# Bigger grammar: the middle wall line is any piecewise-constant depth y(x) with breaks on a 0.5 m grid, and any piece may be
# "no wall" (open plan, gaps). Found exactly by dynamic programming over the breaks. Each piece costs LAM nats, the description
# length of one piece (log of 41 depths times 31 break positions = 7.1 nats), fixed before scoring. Run: plan_dp.py A|B
import os, sys, json
VILLA = sys.argv[1]
if VILLA == "B": os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
sys.argv = [sys.argv[0], VILLA, "nomult"]
import numpy as np, plan_map as PM
LAM = float(np.log(41 * 31))
LMIN = float(os.environ.get("LMIN", "0"))     # shortest wall piece in m (a room-width rule); gaps (doors) may be shorter
TAG = os.environ.get("TAG", "")
XS = np.arange(0.0, 15.0 + 1e-9, 0.5)

def piece_table(sc, ys):
    """S[k, a, b]: log-likelihood ratio of a wall at ys[k] from XS[a] to XS[b] (summed over looks)."""
    S = np.zeros((len(ys), len(XS), len(XS)))
    kk = [int(np.argmin(abs(sc.y - y))) for y in ys]
    for (xc, _), (P, _) in zip(sc.looks, sc.tabs):
        idx = np.searchsorted(xc, XS - 1e-9); idx_hi = np.searchsorted(xc, XS + 1e-9)
        Pk = P[:, kk]                                            # (nx+1, nk)
        S += (Pk[idx_hi][None, :, :].transpose(2, 0, 1) - Pk[idx][:, None, :].transpose(2, 0, 1))
    return S                                                     # S[k, a, b] = P[hi(b), k] - P[lo(a), k]

def best_line(S, ys):
    nk, n = S.shape[0], len(XS)
    # state k in 0..nk-1 = wall at ys[k]; state nk = no wall; best[b, s] = best score of [0, XS[b]] ending with a piece in state s
    best = np.full((n, nk + 1), -np.inf); back = {}
    best[0, :] = 0.0
    for b in range(1, n):
        for a in range(b):
            prev = best[a]                                     # (nk+1,)
            for s in range(nk + 1):
                if s < nk and XS[b] - XS[a] < LMIN - 1e-9:
                    continue
                gain = (S[s, a, b] if s < nk else 0.0) - LAM          # every piece, wall or gap, costs its description length
                # the previous piece must be in a different state (otherwise it is the same piece)
                p = prev.copy(); p[s] = -np.inf if a > 0 else 0.0
                j = int(np.argmax(p)); v = p[j] + gain
                if v > best[b, s]: best[b, s] = v; back[(b, s)] = (a, j)
    s = int(np.argmax(best[n - 1])); b = n - 1; pieces = []
    while b > 0:
        a, j = back[(b, s)]
        if s < nk: pieces.append((float(ys[s]), float(XS[a]), float(XS[b])))
        b, s = a, j
    return float(best[n - 1].max()), sorted(pieces, key=lambda t: t[1])

if __name__ == "__main__":
    sfx = "_vB" if VILLA == "B" else ""
    looks = {"chest": PM.masked_runs(f"A_bnd_dir{sfx}", "A_bnd_dir_extpert", None),
             "mast3": PM.masked_runs(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (3.0,)),
             "mast46": PM.masked_runs(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (4.6,))}
    ygrid = np.round(np.arange(-0.5, 12.6, 0.05), 2); res = {}
    for floor, use, zt in (("ground", ["chest", "mast3"], 1.5), ("first", ["mast46"], 4.8)):
        sc = PM.Scorer([(looks[k][0], looks[k][1] + looks[k][2]) for k in use], ygrid)
        out = []
        for D in np.arange(11.0, 13.01, 0.5):
            ys = np.arange(2.0, D - 2.0 + 1e-9, 0.25); S = piece_table(sc, ys)
            v, pieces = best_line(S, ys); out.append((v + sc.seg(D, 0.0, 15.0), D, pieces))
        out.sort(key=lambda t: -t[0]); v, D, pieces = out[0]
        xc = looks[use[0]][0]
        m, f, t = PM.length_error([(0.0, 0.0, 15.0), (D, 0.0, 15.0)] + pieces, xc, zt)
        key = f"{floor} from {'+'.join(use)}"
        res[key] = dict(depth=float(D), pieces=pieces, error=round((m + f) / t, 3), missed=m, false=f, true=t)
        print(VILLA, key, json.dumps(res[key]), flush=True)
    json.dump(res, open(f"/home/hex/Clew/results/oneside/plan_dp_{VILLA}{TAG}.json", "w"), indent=1)
