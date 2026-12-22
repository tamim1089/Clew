"""One plate filter for all sides of a house together (the plate is the same everywhere). BEST CASE: the copy is built and fitted from the same outer wall echo. Truth, sway and made-up walls as in own_body_fit.py, plus receiver noise 70 dB under the outer wall.
Per height pair and band part ONE complex number for the house; the known part (distance, height pair, tilt) is calculated for each side. Beside it a steady part for each side and depth, which stays in the data.
Forms: 'same' all sides as they are, 'level' each side divided by its own level at depth a, 'quiet' as level and loud places counted less (sum of absolute errors instead of squares).
Usage: VILLA=G501 TILT=10 python own_body_four.py same level quiet"""
import os, sys; import numpy as np, own_body_fit as O; T = O.T
C, DD, TILT = O.C, O.DD, O.TILT; v = O.v; SIDES = ("west", "east", "back") + (("boom",) if v == "G502" else ())
def known(a, f): return np.array([[np.sqrt(np.mean(abs(T.height(a, TILT, *T.PAIRS[p % 3])[(T.F >= f[b]) & (T.F <= f[b + 1])]) ** 2)) / (2 * a) for b in range(4)] for p in range(6)])
def fit(D, meta, form):
    est = [np.zeros_like(q[:, :, m["at"]]) for q, m in zip(D, meta)]
    for p in range(6):
        for b in range(4):
            tap, col, y, sl, wt = [], [], [], [], []; n = 0; tot = sum(len(m["at"]) for m in meta); at0 = 0
            for q, m in zip(D, meta):
                r = O.wallecho(q, m["d"])[p, :, b]; k = int(round(m["a"] / (m["d"][1] - m["d"][0]))); base = (r / np.median(abs(r)))[:, None] * q[p, :, :, b][:, m["at"] - k] * m["g"][p, b]; ph = r / abs(r); na = len(m["at"]); Z = np.zeros((base.size, tot), complex); Z[:, at0:at0 + na] = np.kron(ph[:, None], np.eye(na)); at0 += na
                Y = q[p, :, :, b][:, m["at"]].ravel(); w = 1. if form == "same" else 1 / np.sqrt(np.median(abs(Y) ** 2)); tap.append(base.ravel()); col.append(Z); y.append(Y); wt.append(np.full(len(Y), w)); sl.append(slice(n, n + len(Y))); n += len(Y)
            t, Y, w = np.concatenate(tap), np.concatenate(y), np.concatenate(wt); s = abs(t * w).max() / w.max(); A = np.c_[t / s, np.concatenate(col)]
            u = w.copy()
            for _ in range(12 if form == "quiet" else 1):
                h = np.linalg.lstsq(A * u[:, None], Y * u, rcond=1e-6)[0]; res = abs(Y - A @ h) * w; u = w / np.sqrt(np.maximum(res, .2 * np.median(res)))
            for i, q in enumerate(sl): est[i][p, :, :, b] = (t[q] / s * h[0]).reshape(est[i].shape[1], -1)
    return est
def main(forms, seeds=(1, 2, 3)):
    raw = [O.load(s) for s in SIDES]; meta = [dict(x=x, d=d, a=a, at=np.flatnonzero(abs(d - a) < DD), g=known(a, f)) for P, x, d, f, a in raw]; out = {F: [] for F in forms}; now = []
    for sd in seeds:
        Q, Cc, W1, W2, top = [], [], [], [], []
        for i, (P, x, d, f, a) in enumerate(raw):
            c = O.truth(P, x, d, f, a, np.random.default_rng(sd)); rng = np.random.default_rng(100 * sd + i); fc = (f[:-1] + f[1:]) / 2; e = O.wallecho(P, d); tp = 10 * np.log10(np.median((abs(e) ** 2).mean((0, 2)))); s = rng.normal(0, .005, len(x))[None, :, None, None]; e1 = np.exp(-4j * np.pi * s * fc / C)
            N = (rng.normal(size=P.shape) + 1j * rng.normal(size=P.shape)) / np.sqrt(2) * 10 ** ((tp - 70) / 20); pulse = np.zeros((1, 1, len(d), 4), complex)
            for b in range(4): ff = np.linspace(f[b], f[b + 1], 101); h = np.hanning(103)[1:-1]; pulse[0, 0, :, b] = (np.exp(4j * np.pi * np.outer(d - a, ff) / C) @ h) / h.sum() * np.exp(2j * np.pi * rng.random())
            w = np.broadcast_to(pulse, (6, 1, len(d), 4)) * e1 * 10 ** ((tp - 43) / 20); Q.append(P * e1 + N); Cc.append(c * e1 ** 2); W1.append(w); W2.append(w * np.where(abs(e) > 1.6 * np.median(abs(e), 1)[:, None], .1, 1.)[:, :, None]); top.append(tp)
        now.append([O.med(P[0][:, :, m["at"]]) - t for P, m, t in zip(raw, meta, top)]); S = lambda A, B: [p + q for p, q in zip(A, B)]; cut = lambda A: [q[:, :, m["at"]] for q, m in zip(A, meta)]
        for F in forms:
            E = fit(S(Q, Cc), meta, F); left = [O.med(c - e) - t for c, e, t in zip(cut(Cc), E, top)]; loss = []
            for W in (W1, W2): Ew = fit(S(S(Q, Cc), W), meta, F); loss.append([-20 * np.log10(abs(((w - (ew - e)) * np.conj(w)).sum()) / (abs(w) ** 2).sum()) for w, ew, e in zip(cut(W), Ew, E)])
            out[F].append([left, *loss])
    now = np.mean(now, 0)
    for F in forms:
        q = np.array(out[F]); print(f"{v} tilt {TILT:.0f}, one filter, form {F} (best case):"); 
        for i, s in enumerate(SIDES): print(f"    {s:5s} scan now {now[i]:6.1f}, left {q[:, 0, i].mean():6.1f} ({q[:, 0, i].min():.1f} to {q[:, 0, i].max():.1f}): {now[i] - q[:, 0, i].mean():5.1f} dB under the scan | made-up wall loses {q[:, 1, i].mean():4.1f} dB, with window gaps {q[:, 2, i].mean():4.1f} dB")
if __name__ == "__main__": main(sys.argv[1:] or ["same", "level", "quiet"])
