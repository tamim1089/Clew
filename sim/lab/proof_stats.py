"""What 40 sealed villas can prove about 99 %. CALCULATED (exact binomial, and a clustered Monte Carlo), no scans used.
Run: .venv/bin/python sim/lab/proof_stats.py   (about 20 s, one core)"""
import numpy as np
from scipy.stats import beta, t as tdist

def low(k_fail, n, conf=.95):
    """Clopper-Pearson one-sided lower bound of the success share, n cases with k_fail failures"""
    return 0.0 if k_fail >= n else float(beta.ppf(1 - conf, n - k_fail, k_fail + 1))

def n_needed(k_fail, p=.99, conf=.95):
    n = k_fail + 1
    while low(k_fail, n, conf) < p: n += 1
    return n

print("A. independent cases needed for 'at least 99 %' (one-sided 95 %): misses -> cases")
print("   " + ", ".join(f"{k}->{n_needed(k)}" for k in range(6)))
print("   a false-person rate of at most 1 per 100 houses needs the same numbers, in houses")

print("\nB. 40 villas: what each result can claim (one-sided 95 %)")
print("   villas passing 40/40, 39/40, 38/40 -> at least " + ", ".join(f"{100*low(k,40):.1f} %" for k in (0, 1, 2)) + " of villas pass")
print("   false people in 40 houses 0, 1, 2 -> rate at most " + ", ".join(f"{100*(1-low(k,40)):.1f} %" for k in (0, 1, 2)))

print("\nC. doorways: 360 open and 360 shut over 40 villas (9 per villa and state)")
print("   ICC = how much doorways of one villa fail together; design effect 1+(9-1)*ICC")
for icc in (0, .05, .1, .2, .4):
    deff = 1 + 8 * icc; neff = 360 / deff
    print(f"   ICC {icc:4.2f}: worth {neff:5.0f} independent doorways | lower bound with 0 misses {100*low(0, neff):.1f} %, 1 miss {100*low(1/deff, neff):.1f} %, 3 misses {100*low(3/deff, neff):.1f} %")

# D. walls: the protocol draws villas again with replacement. How often does it pass a system whose true share is below 99 %?
rng = np.random.default_rng(7); V, SEG, B, N = 40, 15, 2000, 2000
def study(q_hard, m_hard, m_ok, villas=V):
    hard = rng.random(villas) < q_hard
    miss = rng.binomial(SEG, np.where(hard, m_hard, m_ok))
    return 1 - miss / SEG

def rules(x):
    n = len(x); i = rng.integers(0, n, (B, n)); xb = x[i]; m = xb.mean(1)
    point = x.mean(); pct = np.percentile(m, 2.5)
    s = x.std(ddof=1); tl = point - tdist.ppf(.975, n - 1) * s / np.sqrt(n)
    sb = xb.std(1, ddof=1); ok = sb > 0
    tstar = (m[ok] - point) / (sb[ok] / np.sqrt(n)) if ok.any() else np.array([0.])
    bt = point - (np.percentile(tstar, 97.5) if ok.mean() > .5 else np.inf) * s / np.sqrt(n)
    return point >= .99, pct >= .99, tl >= .99, bt >= .99

print("\nD. walls: share of studies that report 'reached' (lower end of the range at or above 99 %), 40 villas, 15 wall pieces each")
print("   cases: (share of hard villas, miss share there, miss share elsewhere) -> true share shown")
print(f"   {'':34s} point value | resampled range | t range | studentised range")
for q, mh, mo in ((.1, .14, .001), (.1, .09, .0011), (.05, .10, .005), (.1, .06, .0), (.0, .0, .01), (.1, .04, .0), (.0, .0, .005), (.0, .0, .002)):
    true = 1 - (q * mh + (1 - q) * mo)
    hit = np.zeros(4)
    for _ in range(N): hit += rules(study(q, mh, mo))
    print(f"   q={q:4.2f} hard={mh:5.3f} else={mo:6.4f} true {100*true:6.2f} % | " + " | ".join(f"{100*h/N:5.1f} %" for h in hit))

print("\nE. how good must the system really be to pass the resampled range 9 times in 10? (misses spread evenly)")
for miss in (.005, .003, .002, .001):
    hit = 0
    for _ in range(N): hit += rules(study(0, 0, miss))[1]
    print(f"   true share {100*(1-miss):.2f} % -> passes {100*hit/N:.0f} % of the time")
