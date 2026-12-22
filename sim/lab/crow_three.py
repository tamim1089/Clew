"""Crow: three kits side by side under the joined rule, 16 and 32 minutes. Calculated from the saved simulated scores, scoring as crow_shift_add.py.
Rule, the same in every row: the first half of the time at all 32 places equally, the second half stayed at the 4 places that sounded most like someone.
A radar listens at one place at a time; two radars listen at two places at once and hear the same shift. A posture shift weighs 0.43 of breathing (Owl, 22:47).
Walking and set-up time between places is not counted.
Usage: python sim/lab/crow_three.py <folder with G501.json G502.json>"""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); exec(open("sim/lab/crow_shift_add.py").read().split("def score(")[0])
SIDE = [range(0, 9), range(9, 18), range(18, 25), range(25, 32)]
order = [p for _, _, p in sorted(((i + .5) / len(s), k, p) for k, s in enumerate(SIDE) for i, p in enumerate(s))]
def listen(e, m2, places, t, radars, beta, rate, rng):
    """[body, len(places)] score: places are taken `radars` at a time, one shift draw per body per time slot"""
    S = e[:, places] * (t / 120)
    if rate:
        slot = np.arange(len(places)) // radars; step = OM.shift_pool(rate, float(t), rng)[rng.integers(0, 20000, (len(e), slot[-1] + 1))]
        S = S + beta * e[:, places] / m2[:, places] * step[:, slot] * np.sqrt(t / 120)
    return S
def run(radars, gain, minutes, rate, beta=0.43, reps=100):
    rng = np.random.default_rng(3); E = OWN * D1 * 10 ** (gain / 10); P = np.zeros(len(B0))
    t1 = minutes * 30.0 * radars / 32; t2 = minutes * 30.0 * radars / 4
    for _ in range(reps):
        for ids in floors.values():
            e, m2 = E[ids], M2[ids]; S = np.zeros_like(e); S[:, order] = listen(e, m2, order, t1, radars, beta, rate, rng)
            y = np.abs(np.sqrt(S) + (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape)) / np.sqrt(2)) ** 2 - 1
            cand = sorted((c for c in ((y[j].clip(0).sum(), np.argsort(y[j])[::-1][:3]) for j in range(len(e))) if c[0] < half), key=lambda c: -c[0])[:3]
            picks = []
            for _c, idx in cand: picks += [int(i) for i in idx if int(i) not in picks]
            picks = (picks + [i for i in order if i not in picks])[:4]
            P[ids] += PB.P(S.sum(1) + listen(e, m2, picks, t2, radars, beta, rate, rng).sum(1), W)
    P /= reps; return "/".join(f"{P[POST == q].mean():.2f}" for q in ("standing", "sitting", "lying"))
print("\n=== three kits, joined rule (crow_three.py, calculated, simulated echoes): share found standing/sitting/lying; shift weight 0.43; sitting still awake, 9.6 shifts an hour; steady radar ===")
for name, radars, gain in (("1 radar ", 1, 0.0), ("2 radars", 2, 0.0), ("2 radars, 8 receivers each", 2, 9.03)):
    for minutes in (16, 32):
        t1 = minutes * 30 * radars / 32; t2 = minutes * 30 * radars / 4
        print(f"  1.0 m from the wall | {name:26s} | {minutes} min total ({t1:.0f} s at 32 places, then {t2:.0f} s at 4) | {run(radars, gain, minutes, 9.6)} | without the shift {run(radars, gain, minutes, 0)}")
print("check of the weight, 2 radars 32 min, one receiver: old weight 1.0 gives", run(2, 0.0, 32, 9.6, beta=1.0))
