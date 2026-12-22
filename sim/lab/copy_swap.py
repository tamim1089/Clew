"""Take the neighbour's copy at one depth out with the help of his copy at the other depth. Simulated.
Copy N-a = own wall x his face (two ways round), copy N = own wall x his face x own wall. So N = (N-a) x own wall echo x one filter for the whole side, place by place, windows and ends of his face included. No plan, only his distance and the walking distance.
Usage: VILLA=G502 python sim/lab/copy_swap.py [high]     high: rows over 2.5 m instead of the 2.0/2.3 m row"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from copy_rest import *; from garden_sub import C0
HALF = .3
def tone(s, S, D, half=HALF): k = np.abs(s.d - D) < half; return spec(S[:, :, k], s.d[k], s.F) * np.exp(4j * np.pi * s.F * D / C0)      # copy with its own depth taken as 0
def put(s, T, D): k = np.abs(s.d - D) < 1.; M = np.zeros_like(s.S); M[:, :, k] = np.stack([pic(t * np.exp(-4j * np.pi * s.F * D / C0), s.d[k], s.F) for t in T]); return M
def filt(X, Y, taps, F, rounds=12):
    """Y = X times a short filter, one per height pair and band for the side; places that differ count less"""
    E = np.exp(-4j * np.pi * F[None] * np.asarray(taps)[:, None, None] / C0); out = np.zeros_like(Y)
    for i in range(len(X)):
        for b in range(4):
            B = X[i, :, None, :, b] * E[None, :, :, b]; y = Y[i, :, :, b]; n = np.linalg.norm(B, axis=(1, 2)) + 1e-30; n = np.maximum(n, .1 * np.median(n)); r = 1 / n
            for _ in range(rounds): A = (B * r[:, None, None]).transpose(0, 2, 1).reshape(-1, len(taps)); G = A.conj().T @ A; c = np.linalg.solve(G + 1e-3 * np.trace(G).real / len(G) * np.eye(len(G)), A.conj().T @ (y * r[:, None]).ravel()); P = np.einsum("ptf,t->pf", B, c); e = np.linalg.norm(y - P, axis=1) / n; r = 1 / n / np.sqrt(np.maximum(e, .3 * np.median(e)) + 1e-12)
            out[i, :, :, b] = P
    return out
def swap(s, S, taps=(-.06, -.03, 0, .03, .06)):
    if not s.nb or s.garden or "N-a" not in s.copies: return s.now_of(S)
    R = outer(S, s.d, s.F); R = R / np.median(np.abs(R)); A, B = tone(s, S, s.copies["N-a"]), tone(s, S, s.copies["N"]); inv = R.conj() / (np.abs(R) ** 2 + .03)
    return S - put(s, filt(B * inv, A, taps, s.F), s.copies["N-a"]) - put(s, filt(A * R, B, taps, s.F), s.copies["N"])
def now_of(s, S):
    if s.garden: return clean(S, s.x, s.d, s.f, s.z, s.a, s.g)[0]
    for D in list(s.copies.values()): S = S - subtract(S, s.x, s.d, s.f, D, 1, 0, (0,))
    return S
Side.now_of = now_of
def fake(s, D, m, db, ph):
    """Made-up wall: plain outer wall's echo, db under it, at depth D on places m"""
    w = s.T0 * np.exp(1j * ph) * 10 ** (db / 20) * m[None, :, None, None]; return np.stack([pic(t * np.exp(-4j * np.pi * s.F * D / C0), s.d, s.F) for t in w])
def judge(s, ways, long=3.):
    """All three measures for each way; made-up wall at the copy's depth, -45 dB, 3 m long and over the whole side, two phases"""
    c = {k: s.plain & s.clear(D) for k, D in s.copies.items() if k != "2N-a"}; G = np.arange(1.2, s.d[-1] - .6, .15); G = G[np.min([np.abs(G - D) for D in s.copies.values()], 0) > .5]; base = np.array([s.level(s.S, D) for D in G]); tab = {}
    for n, f in ways.items():
        Z = f(s.S); r = {}
        for k, m in c.items():
            L = s.level(Z, s.copies[k])[m]; loss, ghost = [], []; o = [q for q in c if q != k]
            for ph in (.5, 2.1):
                for a, b in ((3., 3. + long), (6., 6. + long), (.0, 99.)):
                    on = (s.x > a) & (s.x < b); q = f(s.S + fake(s, s.copies[k], on, -45., ph)) - Z; e = (s.x > max(a, .5) + .5) & (s.x < min(b, s.x[-1] - .5) - .5) & s.plain
                    if e.sum() > 4: loss.append(-45 - np.median(s.level(q, s.copies[k])[e])); ghost += [np.median(s.level(q, s.copies[o[0]])[e]) + 45] if o else []
            r[k] = (np.median(L), np.percentile(L, 90), np.median(loss), max(loss), max(ghost) if ghost else np.nan, m.sum(), np.median(ghost) if ghost else np.nan)
        q = np.array([s.level(Z, D) for D in G]) - base; tab[n] = r; print(f"  {n:16s} " + " | ".join(f"{k} ({v_[5]}): middle {v_[0]:6.1f}, 90 % {v_[1]:6.1f}, wall loses {v_[2]:4.1f} (worst {v_[3]:4.1f}), its ghost at the other depth {v_[6]:5.1f} (worst {v_[4]:5.1f}) dB" for k, v_ in r.items()) + f" | other depths {np.median(q[:, s.plain]):+.1f}, 90 % {np.percentile(q[:, s.plain], 90):+.1f}", flush=True)
    return tab
if __name__ == "__main__":
    for side in ("west", "east", "back"):
        s = Side(side)
        if not s.nb or s.garden: print(v, side, "no neighbour copy in this row"); continue
        print(f"{v} {side}, rows {s.z.round(2).tolist()}"); judge(s, {"raw": lambda S: S, "now": s.now_of, "swap": lambda S: swap(s, S), "swap, 1 tap": lambda S: swap(s, S, (0,)), "swap, 9 taps": lambda S: swap(s, S, np.arange(-.12, .121, .03))})
