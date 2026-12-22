"""Join: the loud 2.4 GHz radio learns a person's movement over time; the fine wide-band radio then looks for exactly that movement. Calculated from the saved own echoes (324 bodies, G501 and G502, simulated).
`own` = energy of a person's echo over the noise of one cell, per place. If the movement is known, the best cell collects this energy in one number z = |sqrt(2 own) + noise|^2, chi square with 2 degrees per place; adding P places with unknown phase gives 2P degrees.
Honest search cost: C cells of the fine map inside the coarse spot of the loud radio (about 1.8 m by 2 m at 0.1 m = 360, with 2 heights 720). Threshold for one wrong place in 100 searches. A learned rhythm that is only r alike keeps r^2 of the energy."""
import json, glob, numpy as np
from scipy.stats import chi2, ncx2
R = [json.loads(l) for f in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_*.jsonl")) for l in open(f)]
B = [(p, np.sort(np.array(o))[::-1]) for r in R for p, o in zip(r["post"], r["own"])]; print(len(B), "bodies")
C, ALIKE = 720, .9
def share(post, gain, places):
    t = chi2.isf(.01 / C, 2 * places); e = np.array([o[:places].sum() for p, o in B if p == post]) * 10 ** (gain / 10) * ALIKE ** 2; return float(ncx2.sf(t, 2 * places, 2 * e).mean()), t
print("best 4 places used (chosen by strength in the loud radio), threshold", round(share("sitting", 0, 4)[1], 1)); print("gain over today   standing sitting lying")
for g, n in ((0, "today"), (4.5, "1.0 m"), (9, "8 receivers at once"), (13.5, "both"), (19.5, "both and 480 s"), (23.5, "both, 480 s, low row 4 dB")): print(f"{g:5.1f} dB {n:28s}", *(f"{share(p, g, 4)[0]:.2f}" for p in ("standing", "sitting", "lying")))
