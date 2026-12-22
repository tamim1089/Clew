"""Several bodies in one house at the same time: 3 people, 1 cat and 1 shoe at places drawn once by the villa's number (never by the result). Simulated.
Uses the traces of people_around.py. The bodies' echoes are added (they do not shade or mirror each other: simplification). Every stop makes one picture for chest height (1.2 m) and one
for floor height (0.2 m). The strongest spot of all stops is reported, everything within 1.0 m of it is cleared, and in that stop spots under SIDE dB below it are taken as its side lobes;
then the next. Called PERSON if the chest picture is stronger than the floor picture there. The shoe does not move, so it gives no signal (steady radar assumed).
Usage: VILLA=G101 HARD=1 python people_house.py      one JSON line; found: [x, y, dB over the alarm level, is person]"""
import os, sys, json
import numpy as np, people_around as Q
O, V, F, C0 = Q.O, Q.V, Q.F, Q.C0; SIDE = float(os.environ.get("SIDE_DB", 10)); T = float(os.environ.get("T", 6)); RCS = dict(person=float(os.environ.get("RCS", -7)), cat=float(os.environ.get("CAT", -15)))


def run(k):
    """k = number of the draw (0 is the one shown on the page)."""
    Z = np.load(Q.OUT); P, G = Z["P"], Z["G"]; n = int(Q.NAME[1:]); rng = np.random.default_rng([77, n, k]); pick = rng.permutation(len(P)); real = []
    for i in pick:                                                                             # bodies stand at least 1.5 m apart
        if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real): real.append(int(i))
    people, cat, shoe = real[:3], real[3], real[4]; ex = V.EXT_T * (np.sqrt(V.HB_EPS) - 1); gx, gy = np.meshgrid(np.arange(0.2, 15, 0.12), np.arange(0.2, Q.D, 0.12)); v = np.c_[gx.ravel(), gy.ravel()]
    pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in Q.TX for j in Q.RX]; _, sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / len(pairs), rng)
    noise = lambda: (rng.standard_normal((len(pairs), len(F))) + 1j * rng.standard_normal((len(pairs), len(F)))).astype(np.complex64) * sig; I = np.zeros((len(Q.STOPS), 2, len(v)))
    for s, (side, q) in enumerate(Q.STOPS):
        a = np.concatenate([Q.ants(side, q, z) for z in Q.ZA]); LL = []
        for z in Q.ZP.values(): r = np.sqrt((v[:, None, 0] - a[None, :, 0]) ** 2 + (v[:, None, 1] - a[None, :, 1]) ** 2 + (z - a[None, :, 2]) ** 2) + ex; LL.append(np.array([r[:, i] + r[:, j] for i, j in pairs], np.float32))
        def image(X): Pf, dL = O.profiles(X, F); return np.array([np.abs(O.sample(Pf, dL, F[0], L).sum(0)) ** 2 for L in LL])
        e = np.array([image(noise()).max() for _ in range(25)]); b = e.std() * np.sqrt(6) / np.pi; thr = e.mean() - 0.5772 * b - b * np.log(-np.log(0.999)); X = noise()
        for c, ids in ((0, people), (1, [cat])):
            amp = 10 ** (-14 / 20) * np.sqrt(4 * np.pi * 10 ** (RCS[("person", "cat")[c]] / 10)) * F / C0
            for p in ids: g0, g1 = G[s, c, 0, p], G[s, c, 1, p]; X = X + np.array([amp * (g1[i] * g1[j] - g0[i] * g0[j]) for i, j in pairs])
        I[s] = image(X) / thr
    found = []; J = I.copy()
    while len(found) < 12:
        s, z, m = np.unravel_index(J.argmax(), J.shape); top = J[s, z, m]
        if top <= 1: break
        found.append([round(float(v[m, 0]), 2), round(float(v[m, 1]), 2), round(float(10 * np.log10(top)), 1), bool(I[s, 0, m] > I[s, 1, m])]); near = np.hypot(*(v - v[m]).T) < 1.0
        J[:, :, near] = 0; J[s][J[s] < top * 10 ** (-SIDE / 10)] = 0
    d = lambda f, i: float(np.hypot(f[0] - P[i][0], f[1] - P[i][1])); called = [f for f in found if f[3]]
    return dict(real=dict(people=P[people].round(2).tolist(), cat=P[cat].round(2).tolist(), shoe=P[shoe].round(2).tolist()), found=found, people_found=sum(any(d(f, i) < 1 for f in called) for i in people), false_people=sum(all(d(f, i) >= 1 for i in people) for f in called),
                cat_called_person=any(d(f, cat) < 1 for f in called), cat_seen=any(d(f, cat) < 1 for f in found))


if __name__ == "__main__":
    R = [run(k) for k in range(int(os.environ.get("DRAWS", 6)))]
    print(json.dumps(dict(status="simulated", villa=Q.NAME, draws=len(R), people=3 * len(R), people_found=sum(r["people_found"] for r in R), false_people=sum(r["false_people"] for r in R), cat_called_person=sum(r["cat_called_person"] for r in R), cat_seen=sum(r["cat_seen"] for r in R), show=R[0])))
