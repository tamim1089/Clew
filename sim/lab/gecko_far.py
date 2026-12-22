"""Gecko: the same people table with the echo changed to 20 m (FAR.md): -26 dB = 1 microwatt, person 5 m inside (claude_far_sums.py);
+20 dB = 25 mW radio seeing over the garden wall; -5 dB = the same through a 25 dB garden wall. Calculated from 1 m simulated echoes, noise only.
Based on: Gecko: decide test rows from the saved echoes (G501, G502, 32 places, simulated, before the edge repair). Rate table of claude_p6_power.py.
Longer listens are a rescale: ASSUMES evidence grows with time, so these are best cases. Calculated.
Predictions written before the first run: at 600 s sitting < 0.5 and lying < 0.2; 7.5 s standing < 0.5; losing one side costs standing < 0.2."""
import glob, json, numpy as np
R = "results/oneside/around/people/v4/s3/"
E, P, S = [], [], []
for q in sorted(glob.glob(R + "echo/own_*.jsonl")):
    for l in open(q):
        j = json.loads(l)
        if "own" in j and j.get("body") == -11.0:
            side = np.load(R + f"cover_{j['villa']}_{j['floor']}.npz")["stops"][:, 0].astype(int)
            for post, o in zip(j["post"], j["own"]): E.append(np.asarray(o, float)); P.append(str(post)); S.append(side)
E, P, S = np.array(E), np.array(P), np.array(S); assert E.shape == S.shape
edge, rate = [0, 20, 40, 80, 160, 1e99], np.array([0, 1 / 17, 7 / 23, 8 / 13, 1])
def found(T, gain=0, drop=()):
    s = (E * ~np.isin(S, drop)).sum(1) * T / 120 * 10 ** (gain / 10); r = rate[np.searchsorted(edge, s, side="right") - 1]
    return {k: round(float(r[P == k].mean()), 2) for k in ("standing", "sitting", "lying")}
for gain in (-26, -17, -5, 20):
    for T in (15, 30, 60, 120): print(f"gain {gain} dB, {T} s a place:", found(T, gain))
for gain in (-5, 20):
    for drop in ((0,), (1,), (2,), (3,), (0, 2), (1, 3), (0, 1), (2, 3)): print(gain, "without sides", [("front", "back", "west", "east")[d] for d in drop], found(120, gain, drop))
