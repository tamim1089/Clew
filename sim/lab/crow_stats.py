"""Crow: what the people and false-mark counts can support. Calculated from stored counts and saved echoes; no detector run.
PYTHONPATH= .venv/bin/python sim/lab/crow_stats.py"""
import glob, json, collections, numpy as np
from scipy.stats import beta, binom, poisson, chi2
def cp(k, n, a=.05):
    return (0 if k == 0 else beta.ppf(a/2, k, n-k+1), 1 if k == n else beta.ppf(1-a/2, k+1, n-k))
print("A. exact 95% intervals, if every case were independent")
for name, k, n in [("standing",73,109),("sitting",12,107),("lying",3,108),("all",88,324),("cat floors",1,108)]:
    print(f"  {name}: {k}/{n} = {k/n:.3f}  [{cp(k,n)[0]:.3f}, {cp(k,n)[1]:.3f}]")
print("  false marks 21 in 54 houses: rate %.2f, Poisson 95%% [%.2f, %.2f]" % (21/54, chi2.ppf(.025,42)/2/54, chi2.ppf(.975,44)/2/54))
E, P, key, villa = [], [], [], []
for q in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_*.jsonl")):
    for l in open(q):
        j = json.loads(l)
        if "own" not in j or j.get("body") != -11.0: continue
        for post, o, xy in zip(j["post"], j["own"], j["people"]):
            E.append(float(np.sum(o))); P.append(post); key.append((j["villa"], j["floor"], tuple(xy))); villa.append((j["villa"], j["floor"]))
E = np.array(E); P = np.array(P)
rate = np.array([0, 1/17, 7/23, 8/13, 1.])[np.searchsorted([20,40,80,160], E, side="right")]
print("B.", len(E), "people,", len(set(key)), "distinct (villa, floor, spot),", len(set(villa)), "villa floors")
rng = np.random.default_rng(1)
for post in ("standing","sitting","lying"):
    m = P == post; ks = [k for k, t in zip(key, m) if t]; v = rate[m]
    g = collections.defaultdict(list)
    for k, x in zip(ks, v): g[k].append(x)
    cl = list(g.values()); means = np.array([np.mean(c) for c in cl])
    bs = [np.concatenate([cl[i] for i in rng.integers(0, len(cl), len(cl))]).mean() for _ in range(5000)]
    pbar = v.mean(); se = np.std(bs); deff = se**2 / (pbar*(1-pbar)/len(v))
    print(f"  {post}: proxy share {pbar:.3f}, {len(v)} trials at {len(cl)} spots, spot bootstrap 95% [{np.percentile(bs,2.5):.2f}, {np.percentile(bs,97.5):.2f}], design effect {deff:.1f}, worth {len(v)/deff:.0f} independent people, spots all-or-nothing {np.mean((means<.05)|(means>.95)):.2f}")
print("C. how many cases to claim 99% (one sided 95%)")
for f in (0,1,2,5):
    n = 1
    while binom.cdf(f, n, .01) > .05: n += 1
    print(f"  {f} misses: need n >= {n} independent people")
for p in (.992, .995, .998):
    n = 100
    while True:
        kmax = int(binom.ppf(.05, n, .01)) - 0
        while binom.cdf(kmax, n, .01) > .05: kmax -= 1
        if kmax >= 0 and binom.cdf(kmax, n, 1-p) >= .8: break
        n += 10
    print(f"  true hit share {p}: {n} people for an 80% chance to pass (allowed misses {kmax})")
print("D. false people, limit 1 in 100 houses (rate 0.01 per house)")
for f in (0,1,3,9):
    n = 1
    while poisson.cdf(f, .01*n) > .05: n += 1
    print(f"  {f} false marks: need {n} houses")
print("E. houses that all pass:  40 houses, 0 fail, upper 95%% bound on failing share %.3f; 299 houses %.4f" % (cp(0,40,.10)[1], cp(0,299,.10)[1]))
