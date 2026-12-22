"""Crow: do waiting for a posture shift and the two-round search add up? Calculated from the saved simulated scores (324 bodies). Same threshold in every row, so the same noise false alarm rate.
Score of a body at a place listened for t s: echo x (t/120)^p [breathing] + echo / modulation x shift step x sqrt(t/120) [a posture that changed, people_owl_moves]. The two rounds are two separate windows for shifts.
Usage: python sim/lab/crow_shift_add.py <folder with G501.json G502.json>"""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); import people_owl_budget as PB, people_owl_moves as OM
B0, FL = PB.load(); _, _, W = PB.curve(B0); M = [b for b in OM.bodies() if b["post"] != "cat"]; assert len(M) == len(B0)
pl = {v: np.array([p[0] for p in PB.places(v)], float) for v in ("G501", "G502")}; assert all(np.allclose(a["own"], b["own"]) for a, b in zip(B0, M))
M2 = np.array([OM.modulation(b, pl[b["v"]]) for b in M]); OWN = np.array([b["own"] for b in B0]); POST = np.array([b["post"] for b in B0])
D1 = np.array([PB.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0) for b in B0]); half = 10 ** (-W[0] / W[1])
floors = {}
for i, b in enumerate(B0): floors.setdefault((b["v"], b["fl"], b["draw"]), []).append(i)
def score(E, m2, t, p, rate, rng):
    """[body, place] score for listening t[place] seconds in one window"""
    S = E * (t / 120) ** p
    if rate:
        step = np.zeros_like(E)
        for s in np.unique(t[t > 0]): k = t == s; step[:, k] = OM.shift_pool(rate, float(s), rng)[rng.integers(0, 20000, (len(E), k.sum()))]
        S = S + E / m2 * step * np.sqrt(t / 120)
    return S
def run(two, rate, p, gain, dist, reps=200):
    rng = np.random.default_rng(3); E = OWN * (D1 if dist else 1) * 10 ** (gain / 10); P = np.zeros(len(B0))
    for _ in range(reps):
        for ids in floors.values():
            e, m2 = E[ids], M2[ids]; first = np.full(32, 60.0 if two else 120.0); S = score(e, m2, first, p, rate, rng); extra = np.zeros(32)
            if two:
                y = np.abs(np.sqrt(S) + (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape)) / np.sqrt(2)) ** 2 - 1
                cand = sorted((c for c in ((y[j].clip(0).sum(), np.argsort(y[j])[::-1][:3]) for j in range(len(e))) if c[0] < half), key=lambda c: -c[0])[:3]
                if not cand: extra += 60.0
                for _, idx in cand: extra[idx] += 32 * 60.0 / (len(cand) * 3)
                k = extra > 0; S2 = np.zeros_like(S); S2[:, k] = score(e[:, k], m2[:, k], extra[k], p, rate, rng)
                S = S + S2
            P[ids] += PB.P(S.sum(1), W)
    P /= reps; return {q: float(P[POST == q].mean()) for q in ("standing", "sitting", "lying")}
f = lambda r: "/".join(f"{r[q]:.2f}" for q in ("standing", "sitting", "lying"))
print("found standing/sitting/lying; same time (64 min, one radar, one receiver at a time) and same threshold")
for kit, gain, dist in (("today", 0.0, False), ("1.0 m + 8 receivers", 9.03, True)):
    for p in (1.0, 0.5):
        print(f"\n{kit}, breathing adds with t^{p}")
        for rate, name in ((9.6, "sits still awake, 9.6 shifts/h"), (62, "desk work, 62 shifts/h")):
            r = {(two, q): run(two, q, p, gain, dist) for two in (False, True) for q in (0, rate)}
            print(f"  {name:32s} plain {f(r[False, 0])} | two rounds {f(r[True, 0])} | shifts {f(r[False, rate])} | both {f(r[True, rate])}")
