"""Crow: what the officer has after each step of the joined rule (two rounds, a posture shift counted). Calculated from saved simulated scores; scoring as crow_shift_add.py.
Round 1: 60 s at each of 32 places, taken side after side (front, back, west, east). Round 2: 480 s at each of 4 parked places. One radar, one person listening place at a time.
Usage: python sim/lab/crow_wait.py <folder with G501.json G502.json>"""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); exec(open("sim/lab/crow_shift_add.py").read().split("def run(")[0])
SIDE = [range(0, 9), range(9, 18), range(18, 25), range(25, 32)]
order = [p for _, _, p in sorted(((i + .5) / len(s), k, p) for k, s in enumerate(SIDE) for i, p in enumerate(s))]; assert sorted(order) == list(range(32))
STEPS = [(f"{m:2d} min, round 1, {m} places heard", m, 0) for m in (4, 8, 16, 24, 32)] + [(f"{32 + 8 * n:2d} min, round 2, {n} of 4 places stayed at", 32, n) for n in (1, 2, 3, 4)]
def run(rate, gain, dist, p=1.0, reps=60):
    rng = np.random.default_rng(3); E = OWN * (D1 if dist else 1) * 10 ** (gain / 10); P = np.zeros((len(STEPS), len(B0)))
    for _ in range(reps):
        for ids in floors.values():
            e, m2 = E[ids], M2[ids]; S = score(e, m2, np.full(32, 60.0), p, rate, rng)
            y = np.abs(np.sqrt(S) + (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape)) / np.sqrt(2)) ** 2 - 1
            cand = sorted((c for c in ((y[j].clip(0).sum(), np.argsort(y[j])[::-1][:3]) for j in range(len(e))) if c[0] < half), key=lambda c: -c[0])[:3]
            extra = np.zeros(32); picks = []
            for _c, idx in cand: extra[idx] += 32 * 60.0 / (len(cand) * 3); picks += [int(i) for i in idx if int(i) not in picks]
            picks += [i for i in order if i not in picks]
            picks = picks[:4]; extra = np.zeros(32); extra[picks] = 480.0; S2 = np.zeros_like(S); S2[:, picks] = score(e[:, picks], m2[:, picks], extra[picks], p, rate, rng)
            for k, (_, m, n) in enumerate(STEPS):
                tot = S[:, order[:m]].sum(1) + (S2[:, picks[:n]].sum(1) if n else 0); P[k, ids] += PB.P(tot, W)
    return P / reps
f = lambda v: "/".join(f"{v[POST == q].mean():.2f}" for q in ("standing", "sitting", "lying"))
print("\n=== the officer's wait, joined rule (crow_wait.py, calculated): share found standing/sitting/lying; sitting still awake, 9.6 shifts an hour, steady radar, same threshold ===")
for kit, gain, dist in (("today", 0.0, False), ("1.0 m + 8 receivers", 9.03, True)):
    a, b = run(9.6, gain, dist), run(0, gain, dist)
    print(kit)
    for k, (name, _, _) in enumerate(STEPS): print(f"  {name:44s} {f(a[k])}   without the shift {f(b[k])}")
