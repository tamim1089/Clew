"""Draw side walls from pairs of separated units (data from left_behind.py line). For each standing place and turn side, every
spot (c, y) on a possible side wall gets the coherent sum of the pairs whose bounce lands within +-0.3 m of it, then
standing places vote. A leak from another echo fits the formula from one standing place only; a wall fits from all that light it.
Usage: VILLA=A duplex_map.py <tag> <yw,yw> [sites x,x,.. or all]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, oneside as O
os.environ.setdefault("DX", "0.05")
import left_behind as LB
CS = np.arange(0.5, 14.51, 0.05); HALF = float(os.environ.get('HALF', '0.4'))
DETECT_DB, VOTES, MIN_RUN = float(os.environ.get("DETECT_DB", "10")), int(os.environ.get("VOTES", "3")), 0.75
SHARE = float(os.environ.get("SHARE", "0.18"))      # set on villa A only, 2026-12-16: true walls 2 to 10 votes of 16, elsewhere at most 2


def load(tag, sites=None, seed=1, pos=0.0, drift=0.0, jit=0.0):
    d = np.load(os.path.join(O.DATA, f"line_{tag}.npz")); tx, rx, yaw, f = d["tx"].astype(float), d["rx"].astype(float), d["yaw"], d["freqs"]
    m = np.ones(len(tx), bool) if sites is None else np.array([min(abs(x - s) for s in sites) < 0.01 for x in tx[:, 0]])
    rng = np.random.default_rng(seed); H, tx, rx, yaw = d["H"][m], tx[m], rx[m], yaw[m]
    n_s = len(np.unique(tx[:, 0])); H, _ = O.add_noise(H, f, LB.DX / 1.0 / (2 * 2), rng)      # 1 m/s, one walk per standing place, 2 heights x 2 turn sides
    return H, tx, rx, yaw, f, rng


def votes(H, tx, rx, yaw, f, yw, walls, ycell=0.25):
    yc = np.arange(0.25, yw - 0.1, ycell); E = []                        # evidence per (site, turn): dB over the row median
    for xt in np.unique(tx[:, 0]):
        for yv in (40.0, -40.0):
            i = np.flatnonzero((tx[:, 0] == xt) & (yaw == yv))
            if len(i) < 100: continue
            t, r = tx[i], rx[i]; P, dL = O.profiles(LB.approaching(H[i], f, t, r), f)
            g = np.round(t[:, 2] * 10 + r[:, 2] * 1000).astype(int); us, gi = np.unique(g, return_inverse=True); A = np.full((len(CS), len(yc)), np.nan)
            for ci, c in enumerate(CS):
                m = (t[:, 0] + r[:, 0]) / 2
                if not ((np.sign(c - m) == np.sign(yv)).any()): continue
                L, s, tan = LB.predict(c, yw, t, r, walls); sg = np.sign(yv)
                x0a, x0b = t[:, 0] + sg * tan * (0 - t[:, 1]), r[:, 0] + sg * tan * (0 - r[:, 1])     # both legs must enter through the facade
                ok = (np.sign(c - m) == sg) & (tan > 0.30) & (tan < 2.2) & (s < yw - 0.05) & (x0a > 0.1) & (x0a < 14.9) & (x0b > 0.1) & (x0b < 14.9)
                if ok.sum() < 20: continue
                v = np.where(ok, O.sample(P, dL, f[0], L[:, None])[:, 0], 0); ys = yw - s
                for yi, y in enumerate(yc):
                    w = np.where(ok, np.cos(np.clip((ys - y) / HALF, -1, 1) * np.pi / 2) ** 2, 0); n = (w > 0).sum()
                    if n < 5 * len(us): continue
                    a = np.bincount(gi, v.real * w, len(us)) + 1j * np.bincount(gi, v.imag * w, len(us))
                    A[ci, yi] = 10 * np.log10((np.abs(a) ** 2).sum() / (w ** 2).sum() + 1e-30)
            seen = np.isfinite(A).sum(0) > 20; med = np.full(len(yc), np.nan); med[seen] = np.nanmedian(A[:, seen], 0); E.append(((xt, yv), A if os.environ.get("ABS") else A - med))
    return yc, E


def detect(yc, E):
    """Cell = local maximum over +-0.3 m in x, DETECT_DB over the row, from at least VOTES standing places (or all that light it if fewer)."""
    k = 6; N = np.zeros(E[0][1].shape); S = N.copy()
    for _, A in E:
        a = np.where(np.isfinite(A), A, -99); pk = np.zeros(a.shape, bool)
        for i in range(len(CS)):
            lo, hi = max(0, i - k), min(len(CS), i + k + 1); pk[i] = a[i] >= a[lo:hi].max(0) - 1.0
        hit = pk & (a > DETECT_DB); N += np.isfinite(A); n2 = hit.copy(); n2[1:] |= hit[:-1]; n2[:-1] |= hit[1:]; S += n2      # one 5 cm step of tolerance
    return N, S


def segments(yc, N, S):
    ok = (S >= VOTES) & (S >= SHARE * N); out = []
    step = yc[1] - yc[0]; score = ok.sum(1)
    order = np.argsort(-(score + 1e-3 * S.sum(1))); used = np.zeros(len(CS), bool)
    for i in order:
        if used[i] or score[i] * step < MIN_RUN: continue
        lo, hi = max(0, i - 6), min(len(CS), i + 7); used[lo:hi] = True; on = ok[max(0, i - 1):i + 2].any(0); a = None
        for j in range(len(yc) + 1):
            if j < len(yc) and on[j]: a = j if a is None else a
            elif a is not None:
                if (j - a) * step >= MIN_RUN: out.append((round(float(CS[i]), 2), float(yc[a] - step / 2), float(yc[j - 1] + step / 2)))
                a = None
    return out


SOFT_T = float(os.environ.get("SOFT_T", "4.5"))   # set on villa A, front room, 2026-12-16: elsewhere at most 3.3, true walls at least 6.4


def soft(yc, A, along=5):
    """Add the evidence of all standing places (dB over the row median, clipped so one place cannot decide), average it over
    1.25 m of wall and express it in robust standard deviations of the same row."""
    n = np.isfinite(A).sum(0); Z = np.nanmean(np.clip(A, -6, 20), 0) * np.sqrt(n); Z[n < 4] = np.nan; k = along // 2
    p = np.pad(Z, ((0, 0), (k, k)), constant_values=np.nan); Z = np.nanmean(np.stack([p[:, i:i + len(yc)] for i in range(along)]), 0)
    Z = Z - np.nanmedian(Z, 0); return Z / (1.4826 * np.nanmedian(np.abs(Z), 0) + 1e-9)


def soft_segments(yc, Z, y0):
    ok = np.where(np.isfinite(Z), Z, -9) > SOFT_T; ok[:, yc < y0] = False; out = []; step = yc[1] - yc[0]
    used = np.zeros(len(CS), bool)
    for i in np.argsort(-np.where(ok, Z, 0).sum(1)):
        if used[i] or ok[i].sum() * step < MIN_RUN: continue
        used[max(0, i - 8):i + 9] = True; on = ok[max(0, i - 1):i + 2].any(0); a = None
        for j in range(len(yc) + 1):
            if j < len(yc) and on[j]: a = j if a is None else a
            elif a is not None:
                if (j - a) * step >= MIN_RUN: out.append((round(float(CS[i]), 2), max(y0, float(yc[a] - step / 2)), float(yc[j - 1] + step / 2)))
                a = None
    return out


def truth_at(z):
    return [(a, s0, s1) for a, s0, s1 in O.perp_truth(z) if 0.3 < a < 14.7]


def auto_rows(z=3.2):
    """Facing walls of this villa from the villa file (gate L8 is still open): y, or y:x0:x1 when the wall is not full width."""
    w = sorted((round(w["at"], 3), w["a"], w["b"]) for w in V.WALLS if w["axis"] == "x" and w["at"] > 0.5 and w["z"][0] <= z <= w["z"][1])
    return ",".join(f"{y:g}" if b - a > 14.0 else f"{y:g}:{a:g}:{b:g}" for y, a, b in w)


if __name__ == "__main__":
    import pauli
    if sys.argv[2] == "auto": sys.argv[2] = auto_rows()
    tag, rows = sys.argv[1], [tuple(float(v) for v in q.split(":")) for q in sys.argv[2].split(",")]; yws = [r[0] for r in rows]; sites = None if len(sys.argv) < 4 or sys.argv[3] == "all" else [float(q) for q in sys.argv[3].split(",")]
    H, tx, rx, yaw, f, _ = load(tag, sites, seed=int(os.environ.get("SEED", "1"))); walls = O.walls_known("A_bnd"); segs = []; lit = {}; tr = truth_at(float(np.round(tx[0, 2], 2)))
    for k, yw in enumerate(yws):
        if k and os.environ.get("FRONT", "1") == "1":                    # rows behind: add the delay of the room walls in front (y, or y:x0:x1)
            r = rows[k - 1]; r = (r[0], -99.0, 99.0) if len(r) == 1 else r; walls = walls + [(r[0], V.INT_T, V.HB_EPS, (lambda x, r=r: ((x >= r[1]) & (x <= r[2])).astype(float)))]
        yc, E = votes(H, tx, rx, yaw, f, yw, walls); N, S = detect(yc, E); y0 = 0 if k == 0 or rows[k - 1][1:] else yws[k - 1]
        sg = soft_segments(yc, soft(yc, np.array([a for _, a in E])), y0); segs += sg
        for a, s0, s1 in tr:
            i = int(round((a - CS[0]) / 0.05)); m = (yc > max(s0, y0)) & (yc < min(s1, yw))
            if m.any(): lit[f"x {a} wall {yw}"] = dict(lit=round(float((N[i, m] >= VOTES).mean()), 2), seen=round(float((S[i - 1:i + 2, m].max(0) >= VOTES).mean()), 2))
        np.savez(os.path.join(O.DATA, f"duplex_{tag}{os.environ.get('OUT', '')}_{yw}.npz"), yc=yc, N=N, S=S, A=np.array([a for _, a in E]), who=np.array([w for w, _ in E]))
    r = dict(status="simulated", tag=tag, rows=sys.argv[2], guess5=pauli.score([(x, 0.0, max(yws)) for x in (5.0, 10.0)], tr), sites=sites or "all", segments=segs, truth=tr, lit=lit, **pauli.score(segs, tr)); print(json.dumps(r))
    json.dump(r, open(os.path.join(O.RES, f"duplex_{tag}{os.environ.get('OUT', '')}.json"), "w"), indent=1)
