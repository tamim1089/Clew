"""Crow: does 'short look everywhere, then stay at the best places' (bat feeding buzz / sequential test) hear more people than equal time everywhere?
Calculated on saved echoes (G501, G502, 32 places, 120 s, old distances, -11 dBsm). Simple energy detector, not the project's detector; false alarm 1e-6 per cell for every scheme."""
import glob, json, numpy as np
from scipy.stats import ncx2, chi2
E, P = [], []
for q in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_*.jsonl")):
    for l in open(q):
        j = json.loads(l)
        if "own" not in j or j.get("body") != -11.0: continue
        for post, o in zip(j["post"], j["own"]): E.append(np.asarray(o, float)); P.append(post)
E = np.array(E); P = np.array(P); N = E.shape[1]; rng = np.random.default_rng(2); pfa = 1e-6
thr = lambda k: chi2.ppf(1 - pfa, 2 * k)
def power(energy, k): return ncx2.sf(thr(k), 2 * k, np.maximum(2 * energy, 1e-9))
def flat(): return power(E.sum(1), N)
def best(k): return power(np.sort(E, 1)[:, ::-1][:, :k].sum(1), k)          # places picked with the truth: ceiling only
def two(k, share, who=1, reps=200):                                                # round 1 uses 'share' of the time, round 2 the rest on k places picked from noisy round 1
    out = np.zeros(len(E))
    for _ in range(reps):
        a = np.sqrt(E * share); y = np.abs(a + (rng.standard_normal(E.shape) + 1j * rng.standard_normal(E.shape)) / np.sqrt(2)) ** 2
        idx = np.argsort(y, 1)[:, ::-1][:, :k]; e2 = np.take_along_axis(E, idx, 1).sum(1) * (1 - share) * N / (k * who)
        out += power(e2, k)                                                 # decide on round 2 alone, so the pick does not bias the threshold
    return out / reps
for name, v in [("equal time, 32 places", flat()), ("ceiling: best 3 places known (same 120 s)", best(3)),
                ("two rounds, half then best 3", two(3, .5)), ("two rounds, half then best 8", two(8, .5)), ("two rounds, quarter then best 3", two(3, .25)), ("half then best 3, round 2 shared by 3 people", two(3, .5, 3)), ("half then best 3, shared by 3 people + 6 false hints", two(3, .5, 9))]:
    print(f"{name:44s}", " ".join(f"{p} {v[P == p].mean():.2f}" for p in ("standing", "sitting", "lying")))
