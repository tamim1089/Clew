"""Crow: two-round search on the project's budget (people_owl_budget: found = logistic of the summed echo, fitted on the detector's own runs). Simulated echoes, calculated time sharing.
Round 1: all 32 places for half (or a quarter) of the same 32 x 120 s. Round 2: the rest parked at the best 3 places of up to `who` suspects, picked from a noisy round 1; suspects already loud enough are skipped.
p = 1: breathing stays in step, echo sum grows with time. p = 0.5: energy detector. Usage: python sim/lab/crow_search.py docs/debate/agents/crow"""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); import people_owl_budget as O
B, FL = O.load(); S, h, w = O.curve(B); POST = np.array([b["post"] for b in B]); OWN = np.array([b["own"] for b in B])
D1 = np.array([O.dist_gain(b["v"], b["fl"], b["pos"], b["post"], 1.0) for b in B])
spot = [(b["v"], b["fl"], tuple(np.round(b["pos"], 1))) for b in B]; U = sorted(set(spot)); groups = [np.array([i for i, s in enumerate(spot) if s == u]) for u in U]
floors = {}
for i, b in enumerate(B): floors.setdefault((b["v"], b["fl"], b["draw"]), []).append(i)
half = 10 ** (-w[0] / w[1]); TOT = 32 * 120.0
def alloc(E, share, who, hints, p, rng, k=3):
    """time at each of the 32 places for one floor, E = its bodies' echo per place at 120 s"""
    a = share * TOT / 32; y = np.abs(np.sqrt(E * (a / 120) ** p) + (rng.standard_normal(E.shape) + 1j * rng.standard_normal(E.shape)) / np.sqrt(2)) ** 2 - 1
    cand = [(y[j].clip(0).sum(), np.argsort(y[j])[::-1][:k]) for j in range(len(E))]
    cand += [(rng.uniform(0, half), rng.choice(32, k, replace=False)) for _ in range(hints)]
    pick = sorted((c for c in cand if c[0] < half), key=lambda c: -c[0])[:who]
    t = np.full(32, a)
    if not pick: return np.full(32, 120.0)
    for _, idx in pick: t[idx] += (TOT - 32 * a) / (len(pick) * k)
    return t
def run(share=None, who=1, hints=0, p=1.0, dist=False, gain=0.0, reps=60, seed=3):
    rng = np.random.default_rng(seed); Eall = OWN * (D1 if dist else 1) * 10 ** (gain / 10); P = np.zeros(len(B)); false = 0.0
    n = 1 if share is None else reps
    for _ in range(n):
        for key, ids in floors.items():
            E = Eall[ids]; t = np.full(32, 120.0) if share is None else alloc(E, share, who, hints, p, rng)
            P[ids] += O.P((E * (t / 120) ** p).sum(1), w)
            fl = next(f for f in FL if (f["v"], f["fl"], f["draw"]) == key)
            for y, m in enumerate(fl["marks"]):
                j = fl["ok"][y]
                if j in fl["matched"] or np.hypot(m[0] - fl["cat"][0], m[1] - fl["cat"][1]) <= 1: continue
                o = np.array(fl["rec"]["info"][j]["own"], float); false += min(1.0, float(O.P((o * (t / 120) ** p).sum(), w) / O.P(o.sum(), w)))
    return P / n, false / n / (len(floors) / 2)
def interval(v, post):
    rng = np.random.default_rng(1); out = []
    for _ in range(3000):
        ids = np.concatenate([groups[g] for g in rng.integers(0, len(groups), len(groups))]); ids = ids[POST[ids] == post]; out.append(v[ids].mean())
    return np.quantile(out, [.025, .975])
def line(name, **k):
    v, f = run(**k); s = []
    for post in ("standing", "sitting", "lying"):
        lo, hi = interval(v, post); s.append(f"{post} {v[POST == post].mean():.2f} [{lo:.2f},{hi:.2f}]")
    print(f"{name:44s}", " ".join(s), f"| recorded false marks kept {f:.2f}/house")
    return v
print(f"bodies {len(B)}, spots {len(U)}, floors {len(floors)}, half found at summed echo {half:.0f}; counted found", {q: int(sum(b['found'] for b in B if b['post'] == q)) for q in ('standing', 'sitting', 'lying')})
for p in (1.0, 0.5):
    print(f"\n=== p = {p} ({'breathing stays in step' if p == 1 else 'energy detector'}) ===")
    for nm, kw in (("today", {}), ("1.0 m", dict(dist=True)), ("8 receivers (+9 dB)", dict(gain=9.03)), ("1.0 m + 8 receivers", dict(dist=True, gain=9.03))):
        line(f"{nm}: 32 places x 120 s", p=p, **kw)
        for who, hints, sh in ((1, 0, .5), (3, 0, .5), (3, 6, .5), (3, 0, .25)):
            line(f"   two rounds, {int(sh * 100)} % first, {who} suspects, {hints} false hints", share=sh, who=who, hints=hints, p=p, **kw)
