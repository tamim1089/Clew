"""Calculation, not a detector run: one radar at 32 places x 2 min against 8 units that stay 20 or 60 min. Uses the noise-free echo of every body at every place saved by the pair test (own, 120 s) and the share found per summed echo in those same runs. Simulated.
Longer listening: `kind` = all energy counts in full; `strict` = energy of the 2 minute blocks added without knowing the rhythm, so the summed echo must be larger by sqrt(looks / 32).
Large movements: person's own rate from a gamma law (mean, SD per hour), times at random; one event brings G dB more than 2 min of breathing at the same place (ASSUMED, no measurement yet). Units that stay hear the same event together."""
import json, glob, numpy as np, people_v3_decide as DE
rng = np.random.default_rng(1); R = "results/oneside/around/people/v4/s3/echo"; X = []
for f in sorted(glob.glob(R + "/own_G50?_[01].jsonl")):
    for l in open(f):
        r = json.loads(l); ok = [m for y, (m, i) in enumerate(zip(r["found"], r["info"])) if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]), r["villa"])[1])) >= DE.KCUT]; u, w = set(), set()
        for q, x, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(r["people"]) for y, m in enumerate(ok)):
            if q <= 1 and x not in u and y not in w: u.add(x); w.add(y)
        X += [(r["post"][x], np.array(r["own"][x]), x in u) for x in range(3)]
s = np.array([x[1].sum() for x in X]); f = np.array([x[2] for x in X]); E = np.array([0, 10, 20, 40, 80, 160, 1e18]); rate = np.array([f[(s >= a) & (s < b)].mean() for a, b in zip(E[:-1], E[1:])]); P = lambda v: rate[np.clip(np.searchsorted(E, v, side="right") - 1, 0, 5)]
# 8 of the 32 places: two of each side, evenly spread, as people_v4_run.choose does
sides = [np.arange(a, a + 8) for a in (0, 8, 16, 24)]; st = np.load("results/oneside/around/people/v4/s3/cover_G501_0.npz")["stops"]; g = [np.flatnonzero(st[:, 0] == q) for q in range(4)]; eight = np.concatenate([k[np.unique(np.round((np.arange(m) + .5) * len(k) / m - .5).astype(int))] for k in g for m in [max(1, round(8 * len(k) / 32))]]); print("places per side", [len(k) for k in g], "the units", eight.tolist())
def share(post, idx, T, mean=0, sd=1, G=0., down=0., n=300):
    O = np.array([x[1][idx] for x in X if x[0] == post]) * 10 ** (-down / 10); out = []
    for strict in (False, True):
        v = []
        for _ in range(n if mean else 1):
            lam = rng.gamma((mean / sd) ** 2, sd ** 2 / mean, len(O)) if mean else np.zeros(len(O)); k = rng.poisson(lam[:, None] * T / 60, (len(O), len(idx))) if len(idx) == 32 else np.repeat(rng.poisson(lam * T / 60)[:, None], len(idx), 1); z = (O * (T / 2 + k * 10 ** (G / 10) * 10 ** (down / 10))).sum(1); v.append(P(z / (max(1, np.sqrt(len(idx) * T / 2 / 32)) if strict else 1)).mean())
        out.append(round(float(np.mean(v)), 2))
    return out[0] if out[0] == out[1] else f"{out[1]} to {out[0]}"
C = (("32 x 2 min", np.arange(32), 2), ("8 x 8 min", eight, 8), ("8 x 20 min", eight, 20), ("8 x 60 min", eight, 60)); print("share called a person, strict to kind |", " | ".join(c[0] for c in C))
for post, m, sd in (("standing", 0, 1), ("sitting", 9.6, 8.3), ("sitting", 62.4, 47.0), ("lying", 6.8, 4.7)):
    if m:
        for G in (5, 10, 15): print(f"{post}, with movements {m}/h, {G} dB each:", " | ".join(str(share(post, c[1], c[2], m, sd, G)) for c in C))
    print(f"{post}, breathing only:", " | ".join(str(share(post, c[1], c[2])) for c in C)); print(f"{post}, keeps still on purpose (half the movement, assumed):", " | ".join(str(share(post, c[1], c[2], down=6)) for c in C))
