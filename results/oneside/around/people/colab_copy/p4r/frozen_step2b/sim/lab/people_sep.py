"""Several people at once, told apart by their own timing. Simulated.
Each body moves with its own slow pattern (breathing and sway), and every bounce of one body moves with that same pattern. So: make a picture for each slow pattern (cosines up to FMAX), add
the power of all patterns and all ten stops, take the strongest spot, read that spot's own pattern in every stop, take its height from the part that moves with it, remove everything that
moves with it (the body AND its bounces), and look again. Same idea as pulling breathing apart with ICA (Yue et al., DeepBreath, IMWUT 2018), here by spot instead of by ICA.
Motion model: 5 mm steps traced, scaled to a pattern of 2.5 mm rms; breathing 0.20 to 0.33 Hz for people, 0.33 to 0.6 Hz for the cat, plus slow sway, half of the energy each (my assumption).
Usage: VILLA=G41 ... T=20 python people_sep.py <part 0-2> [draws]    3 people, 1 cat, 1 shoe (NP, NC to change); one JSON line per draw, same fields as people_fuse.py house"""
import os, sys, json
import numpy as np, people_fuse as PF
from scipy.stats import chi2
PA, O, F, C0 = PF.PA, PF.O, PF.F, PF.C0; T = float(os.environ.get("T", 20)); FMAX = float(os.environ.get("FMAX", 0.4)); RATE = 4.0; NP, NC = int(os.environ.get("NP", 3)), int(os.environ.get("NC", 1)); HS, TALL = PF.HS, PF.TALL


def motion(rng, cat):
    """One unit-length, zero-mean motion pattern."""
    t = np.arange(int(T * RATE)) / RATE; f = rng.uniform(0.33, 0.6) if cat else rng.uniform(0.20, 0.33); a = np.sin(2 * np.pi * f * t * (1 + 0.03 * rng.standard_normal()) + rng.uniform(0, 6.28)); w = np.fft.rfft(rng.standard_normal(len(t))); q = np.fft.rfftfreq(len(t), 1 / RATE)
    b = np.fft.irfft(w * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), len(t)); s = a / np.linalg.norm(a) + b / np.linalg.norm(b); s -= s.mean(); return s / np.linalg.norm(s)


def main(part, draws):
    PF.T = T; Z = np.load(PA.OUT); P, G = Z["P"], Z["G"]; v, pairs, path, S, sig = PF.setup(); h = len(pairs) // 2; n = int(T * RATE); K = int(np.ceil(2 * FMAX * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, K + 1)]); B /= np.linalg.norm(B, axis=1)[:, None]
    d = np.arange(-.4, .41, .1); X, Y, Q = np.meshgrid(d, d, HS, indexing="ij"); loc = np.c_[X.ravel(), Y.ravel(), Q.ravel()]; amp = {c: 10 ** (-14 / 20) * np.sqrt(4 * np.pi * 10 ** (PF.RCS[c] / 10)) * F / C0 for c in PF.RCS}
    for k in range(part, draws, 3):
        rng = np.random.default_rng([77, int(PA.NAME[1:]), k]); real = []
        for i in rng.permutation(len(P)):
            if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real): real.append(int(i))
        ids = [(0, "person", p) for p in real[:NP]] + [(1, "cat", p) for p in real[3:3 + NC]]; C = np.zeros((10, K, 2, len(v)), np.complex64); D = []; mu = np.zeros(10)
        for s in range(10):
            y = (rng.standard_normal((K, len(pairs), len(F))) + 1j * rng.standard_normal((K, len(pairs), len(F)))).astype(np.complex64) * sig            # noise seen through each slow pattern
            for c, cl, p in ids: g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; y += (B @ motion(rng, c == 1)).astype(np.float32)[:, None, None] * np.array([amp[cl] * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs], np.complex64)
            pr = [O.profiles(q, F) for q in y]; D.append(y)
            for b in range(K): C[s, b] = [O.sample(*pr[b], F[0], L).sum(0) for L in S[s][1]]
            z = O.profiles((rng.standard_normal((len(pairs), len(F))) + 1j * rng.standard_normal((len(pairs), len(F)))).astype(np.complex64) * sig, F); mu[s] = np.mean([np.mean(np.abs(O.sample(*z, F[0], L).sum(0)) ** 2) for L in S[s][1]])
        thr = chi2.isf(1e-3 / (2 * len(v)), 20 * K) / 2; found = []                                                            # 1 false alarm per 1000 empty houses, all spots taken as independent
        for _ in range(14):
            J = sum((np.abs(C[s]) ** 2).sum(0) / mu[s] for s in range(10)); z, m = np.unravel_index(J.argmax(), J.shape)
            if J[z, m] <= thr: break
            r = np.zeros(len(HS)); w = loc + [v[m, 0], v[m, 1], 0]; best = []
            for s in range(10):
                c = C[s, :, z, m]; e = np.linalg.svd(np.array([c.real, c.imag]), full_matrices=False)[2][0]; own = float(np.abs(e @ c) ** 2 / mu[s]); best.append(own)
                if own < 6: continue                                                                                        # this stop does not see the body: leave its data alone
                q = O.sample(*O.profiles(np.tensordot(e, D[s], 1).astype(np.complex64), F), F[0], path(w, S[s][0])); r += (np.minimum(np.abs(q[:h].sum(0)), np.abs(q[h:].sum(0))) ** 2).reshape(X.shape).max((0, 1))
                C[s] -= (e[:, None, None] * np.tensordot(e, C[s], 1)[None]).astype(np.complex64); D[s] = D[s] - (e[:, None, None] * np.tensordot(e, D[s], 1)[None]).astype(np.complex64)
            else: pass
            if max(best) < 6: break
            if all(np.hypot(v[m, 0] - f[0], v[m, 1] - f[1]) > 0.8 for f in found): found.append([round(float(v[m, 0]), 2), round(float(v[m, 1]), 2), round(float(10 * np.log10(J[z, m] / thr)), 2), round(sorted(best)[-2], 1), round(float(10 * np.log10(max(r[HS > TALL].max(), 1e-30) / max(r[HS < TALL].max(), 1e-30))), 1)])
        print(json.dumps(dict(status="simulated", villa=PA.NAME, T=T, draw=k, people=P[real[:NP]].round(2).tolist(), cat=P[real[3]].round(2).tolist() if NC else [-9, -9], shoe=P[real[4]].round(2).tolist(), found=found)), flush=True)


if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 6)
