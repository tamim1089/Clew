"""Wolf: five sums for P6.5 to P6.12. Calculated; per-body echo `own` from the saved G501 detector runs (tuning villa, simulated). Pair fields are never read."""
import json, glob, numpy as np
from scipy.stats import chi2, ncx2, binom
R = [json.loads(l) for f in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_G501_*.jsonl")) for l in open(f)]
B = [dict(post=p, fl=r["floor"], draw=r["draw"], pos=r["people"][x], own=np.array(r["own"][x])) for r in R for x, p in enumerate(r["post"])]
P = len(B[0]["own"]); print("G501 bodies", len(B), "places", P)
# 1 best places against all places
for k in ("standing", "sitting", "lying"):
    S = np.array([np.sort(b["own"])[::-1] for b in B if b["post"] == k]); t = S.sum(1)
    print(k, "median share of summed echo in best 1 / 4 / 8 places:", [round(float(np.median(S[:, :n].sum(1) / t)), 2) for n in (1, 4, 8)], "| median best place over average place, dB", round(float(np.median(10 * np.log10(S[:, 0] / S.mean(1)))), 1), "| median summed", round(float(np.median(t)), 1))
# 2 what an ideal sum-over-places detector needs against the 82 of today's rule
for name, C in (("one spot known", 1), ("house searched, 4e4 cells", 40000)):
    for n in (4, P):
        t = chi2.isf(.01 / C, 2 * n); e = 1.
        while ncx2.sf(t, 2 * n, 2 * e) < .5: e *= 1.02
        print(f"ideal detector, {name}, {n} places: half found at summed echo {e:.0f}; today's rule 82 = {10*np.log10(82/e):.1f} dB worse")
# 3 rule 'drop a mark within D m of one K times stronger': how often would two real people trip it
pairs = [(a, b) for i, a in enumerate(B) for b in B[i + 1:] if (a["fl"], a["draw"]) == (b["fl"], b["draw"])]
ratio = lambda a, b: max(a["own"].sum(), b["own"].sum()) / min(a["own"].sum(), b["own"].sum())
for p in (("standing", "sitting"), ("standing", "lying"), ("standing", "standing"), ("sitting", "sitting")):
    q = np.array([ratio(a, b) for a, b in pairs if sorted((a["post"], b["post"])) == sorted(p)])
    if len(q): print(p, "pairs", len(q), "echo ratio 20 or more:", round(float((q >= 20).mean()), 2), "median ratio", round(float(np.median(q))))
# pairs of any two body spots, standing beside sitting at the SAME spot (same walls), so the ratio is posture alone
st = np.median([b["own"].sum() for b in B if b["post"] == "standing"])
for k in ("sitting", "lying"): print("median standing over median", k, "=", round(float(st / np.median([b["own"].sum() for b in B if b["post"] == k])), 1))
# 4 chest movement d seen by back echo against forward shadow (bistatic angle beta): phase = 4 pi d cos(beta/2) / lambda
lam = 3e8 / 3.2e9; d = .004
for beta in (0, 90, 150, 170, 180):
    ph = 4 * np.pi * d * abs(np.cos(np.radians(beta) / 2)) / lam
    print(f"angle between sender and receiver {beta:3d} deg: phase swing of a {1000*d:.0f} mm chest {ph:.3f} rad")
for w in (.30, .45): print(f"shadow of a {w} m wide chest growing by 5 mm across the line: {20*np.log10(.005/w):.0f} dB under the whole shadow")
# heart against breathing
for h in (.1, .5): print(f"heart {h} mm against breathing 5 mm: {20*np.log10(h/5):.0f} dB")
# 6 statistics
for k in (1, 3): print(f"0 failures in n cases proves rate below 1 in 100 with {95} % only from n = {int(np.ceil(np.log(.05)/np.log(.99)))}")
for fails in (1, 3, 5):
    n = 100
    while binom.cdf(fails, n, .01) > .05: n += 1
    print(f"with {fails} failures allowed: {n} independent cases")
icc = .3; m = 3; de = 1 + (m - 1) * icc; print(f"3 people per house, same-house likeness {icc}: design effect {de:.1f}, so 299 independent people become {int(299*de)} people")
# 7 height of the first echo from two antenna rows
c = 3e8; dr = c / 2 / 3.2e9
for z in (2.0,):
    for rng in (3., 6.):
        dz = 1.4  # m between rows 2.0 and 0.6
        # d_low^2 - d_high^2 = (h-0.6)^2 - (h-2.0)^2 = 2*1.4*h - (4-0.36)  ->  dh = rng*sqrt2*sd_range/1.4
        for sd in (.01, .047):
            print(f"two rows 1.4 m apart, range {rng} m, distance error {100*sd:.1f} cm each: height error {rng*np.sqrt(2)*sd/dz:.2f} m")
