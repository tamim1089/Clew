"""People from all ten standing places together. Simulated. people_around.py trusts the one strongest place, so a wall bounce seen from there wins. Here every place gives a picture
(power over the empty picture's mean, at 1.2 m and 0.2 m height) and the pictures are added spot by spot: a real body is at the same spot in all of them, a bounce is not.
Usage: VILLA=G41 ... python people_fuse.py images <stop number> <out dir>    then    python people_fuse.py score <out dir>      env RULE=sum|cap|log|two"""
import os, sys, json, glob
import numpy as np, people_around as PA
O, F, C0, V, A = PA.O, PA.F, PA.C0, PA.V, PA.A
T, RCS = float(os.environ.get("T", 6)), dict(person=float(os.environ.get("RCS", -7)), cat=float(os.environ.get("CAT", -15))); NOISE = 60; HS = np.arange(0.1, 1.85, 0.1); SIDE = float(os.environ.get("SIDE_DB", 10)); TALL = 0.65          # a body higher than this is called a person


def grid():
    gx, gy = np.meshgrid(np.arange(0.2, 15, 0.15), np.arange(0.2, PA.D, 0.15)); return np.c_[gx.ravel(), gy.ravel()]


def images(s, out):
    Z = np.load(PA.OUT); P, G = Z["P"], Z["G"]; side, q = PA.STOPS[s]; rng = np.random.default_rng([int(PA.NAME[1:]), s]); v = grid(); ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); GA = 10 ** (-14 / 20)
    pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in PA.TX for j in PA.RX]; _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / len(pairs), rng)
    noise = lambda: (rng.standard_normal((len(pairs), len(F))) + 1j * rng.standard_normal((len(pairs), len(F)))).astype(np.complex64) * sig
    a = np.concatenate([PA.ants(side, q, z) for z in PA.ZA]); LL = []
    for z in PA.ZP.values(): r = np.sqrt((v[:, None, 0] - a[None, :, 0]) ** 2 + (v[:, None, 1] - a[None, :, 1]) ** 2 + (z - a[None, :, 2]) ** 2) + ex; LL.append(np.array([r[:, i] + r[:, j] for i, j in pairs], np.float32))
    def image(X): Pf, dL = O.profiles(X, F); return np.array([np.abs(O.sample(Pf, dL, F[0], L).sum(0)) ** 2 for L in LL], np.float32)
    E = np.array([image(noise()) for _ in range(NOISE)]); mu = E.mean(); I = np.zeros((2, len(P), 2, len(v)), np.float32)
    for c, db in enumerate(RCS.values()):
        amp = GA * np.sqrt(4 * np.pi * 10 ** (db / 10)) * F / C0
        for p in range(len(P)): g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; I[c, p] = image(np.array([amp * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs]) + noise())
    np.savez(f"{out}/{PA.NAME}_{s}.npz", I=I / mu, E=E / mu, P=P, mu=mu)


RULES = dict(sum=lambda x: x, cap=lambda x: np.minimum(x, 20.0), log=lambda x: np.log1p(x / 3), two=lambda x: np.log1p(np.maximum(x - 3, 0)))


def score(out, rule, stops=range(10)):
    Z = [np.load(f"{out}/{PA.NAME}_{s}.npz") for s in stops]; f = RULES[rule]; P, v = Z[0]["P"], grid(); I = sum(f(z["I"]) for z in Z); E = sum(f(z["E"]) for z in Z)
    e = E.reshape(len(E), -1).max(1); b = e.std() * np.sqrt(6) / np.pi; thr = e.mean() - 0.5772 * b - b * np.log(-np.log(0.999)); R = {}      # 1 false alarm per 1000 empty pictures
    for c, cl in enumerate(PA.ZP):
        J = I[c].max(1); m = J.argmax(1); n = np.arange(len(P)); seen = J[n, m] > thr; right = np.hypot(*(v[m] - P).T) <= 1; tall = I[c][n, 0, m] - I[c][n, 1, m]
        R[cl] = dict(seen=round(float(seen.mean()), 3), right_place=round(float((seen & right).mean()), 3), called_person=round(float((seen & (tall > 0)).mean()), 3), tall=np.where(seen, tall, np.nan).round(2).tolist(), over=(J[n, m] / thr).round(2).tolist())
    return R


def heights(part, out):
    """Height of each body: search 0.1 to 1.8 m (and 0.4 m around the spot found). Only what BOTH antenna heights see counts: the two pictures cross at the true height, a bounce or a
    single row fits any height. Stops are shared over three processes (part 0 to 2)."""
    Z = np.load(PA.OUT); P, G = Z["P"], Z["G"]; I = sum(np.load(f"{out}/{PA.NAME}_{s}.npz")["I"] for s in range(10)); v = grid(); m = I.max(2).argmax(2); ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); GA = 10 ** (-14 / 20)
    d = np.arange(-.4, .41, .1); X, Y, Q = np.meshgrid(d, d, HS, indexing="ij"); pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in PA.TX for j in PA.RX]; h = len(pairs) // 2; R = np.zeros((2, len(P), len(HS)), np.float32)
    for s in range(part, 10, 3):
        side, q = PA.STOPS[s]; rng = np.random.default_rng([int(PA.NAME[1:]), 7, s]); a = np.concatenate([PA.ants(side, q, z) for z in PA.ZA]); _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / len(pairs), rng)
        for c, db in enumerate(RCS.values()):
            amp = GA * np.sqrt(4 * np.pi * 10 ** (db / 10)) * F / C0
            for p in range(len(P)):
                w = np.c_[X.ravel() + v[m[c, p], 0], Y.ravel() + v[m[c, p], 1], Q.ravel()]; r = np.sqrt(((w[:, None] - a[None]) ** 2).sum(-1)) + ex; L = np.array([r[:, i] + r[:, j] for i, j in pairs], np.float32)
                g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; D = np.array([amp * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs]); D = D + (rng.standard_normal(D.shape) + 1j * rng.standard_normal(D.shape)).astype(np.complex64) * sig
                Pf, dL = O.profiles(D, F); q_ = O.sample(Pf, dL, F[0], L); R[c, p] += (np.minimum(np.abs(q_[:h].sum(0)), np.abs(q_[h:].sum(0))) ** 2).reshape(X.shape).max((0, 1))
    np.save(f"{out}/h_{PA.NAME}_{part}.npy", R)


def setup():
    """What every picture needs, per stop: antennas, pairs, noise level and the path tables of the whole house at both heights."""
    v = grid(); ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in PA.TX for j in PA.RX]; S = []
    def path(w, a): r = np.sqrt(((w[:, None] - a[None]) ** 2).sum(-1)) + ex; return np.array([r[:, i] + r[:, j] for i, j in pairs], np.float32)
    for side, q in PA.STOPS: a = np.concatenate([PA.ants(side, q, z) for z in PA.ZA]); S.append((a, [path(np.c_[v, np.full(len(v), z)], a) for z in PA.ZP.values()]))
    _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / len(pairs), np.random.default_rng(0)); return v, pairs, path, S, sig


def house(part, out, draws):
    """3 people, 1 cat and 1 shoe at once, at places drawn by the villa's number. Bodies are added (no shading between them). One JSON line per draw."""
    Z = np.load(PA.OUT); P, G = Z["P"], Z["G"]; v, pairs, path, S, sig = setup(); h = len(pairs) // 2; d = np.arange(-.4, .41, .1); X, Y, Q = np.meshgrid(d, d, HS, indexing="ij"); loc = np.c_[X.ravel(), Y.ravel(), Q.ravel()]
    N = [np.load(f"{out}/{PA.NAME}_{s}.npz") for s in range(10)]; MU = np.array([float(z["mu"]) for z in N])[:, None, None]; E = sum(z["E"] for z in N); e = E.reshape(len(E), -1).max(1); b = e.std() * np.sqrt(6) / np.pi; thr = e.mean() - 0.5772 * b - b * np.log(-np.log(0.999))
    del N, E;  amp = {c: 10 ** (-14 / 20) * np.sqrt(4 * np.pi * 10 ** (RCS[c] / 10)) * F / C0 for c in RCS}
    for k in range(part, draws, 3):
        rng = np.random.default_rng([77, int(PA.NAME[1:]), k]); real = []
        for i in rng.permutation(len(P)):
            if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real): real.append(int(i))
        D = []; noise = lambda: (rng.standard_normal((len(pairs), len(F))) + 1j * rng.standard_normal((len(pairs), len(F)))).astype(np.complex64) * sig
        for s in range(10):
            x = noise()
            for c, cl, ids in ((0, "person", real[:3]), (1, "cat", real[3:4])):
                for p in ids: g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; x = x + np.array([amp[cl] * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs])
            D.append(O.profiles(x, F))
        pw = lambda s, L: np.abs(O.sample(*D[s], F[0], L).sum(0)) ** 2; I = np.array([[pw(s, L) for L in S[s][1]] for s in range(10)], np.float32); found = []; J = I / MU
        while len(found) < 12:
            A_ = J.sum(0); z, m = np.unravel_index(A_.argmax(), A_.shape)
            if A_[z, m] <= thr: break
            each = np.sort(J[:, z, m])[::-1]; r = np.zeros(len(HS)); w = loc + [v[m, 0], v[m, 1], 0]
            for s in range(10): q = O.sample(*D[s], F[0], path(w, S[s][0])); r += (np.minimum(np.abs(q[:h].sum(0)), np.abs(q[h:].sum(0))) ** 2).reshape(X.shape).max((0, 1))
            found.append([round(float(v[m, 0]), 2), round(float(v[m, 1]), 2), round(float(10 * np.log10(A_[z, m] / thr)), 1), round(float(each[1]), 1), round(float(10 * np.log10(r[HS > TALL].max() / r[HS < TALL].max())), 1)])
            near = np.hypot(*(v - v[m]).T) < 1.0
            for s in range(10): top = J[s, :, m].max(); J[s][J[s] < top * 10 ** (-SIDE / 10)] = 0
            J[:, :, near] = 0
        print(json.dumps(dict(status="simulated", villa=PA.NAME, T=T, draw=k, people=P[real[:3]].round(2).tolist(), cat=P[real[3]].round(2).tolist(), shoe=P[real[4]].round(2).tolist(), found=found)), flush=True)      # x, y, dB over alarm, second best stop, high minus low dB


if __name__ == "__main__":
    if sys.argv[1] == "images": images(int(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "heights": heights(int(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "house": house(int(sys.argv[2]), sys.argv[3], int(os.environ.get("DRAWS", 12)))
    elif sys.argv[1] == "final":
        r = score(sys.argv[2], "sum"); z = HS[sum(np.load(f"{sys.argv[2]}/h_{PA.NAME}_{k}.npy") for k in range(3)).argmax(2)]; R = dict(status="simulated", villa=PA.NAME, T=T, spots=z.shape[1])
        for c, cl in enumerate(PA.ZP): seen = np.array(r[cl]["over"]) > 1; R[cl] = dict(seen=int(seen.sum()), right_place=round(r[cl]["right_place"] * z.shape[1]), called_person=int((seen & (z[c] > TALL)).sum()), heights=np.sort(z[c][seen]).round(1).tolist())
        print(json.dumps(R))
    else:
        for rule in os.environ.get("RULE", "sum,cap,log,two").split(","):
            for nm, st in (("street", range(3)), ("all", range(10))): r = score(sys.argv[2], rule, st); print(json.dumps(dict(status="simulated", villa=PA.NAME, rule=rule, use=nm, spots=len(r["person"]["over"]), **{c: {k: q for k, q in r[c].items() if k not in ("tall", "over")} for c in r})))
