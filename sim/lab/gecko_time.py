"""Gecko: how many people are found if each place listens T seconds in place of 120? Saved echoes (G501, G502, 32 places), rate table of claude_p6_power.py. ASSUMES evidence grows in step with time and energy. Calculated."""
import glob, json, numpy as np
R = "/home/hex/Clew/results/oneside/around/people/v4/s3/echo/own_*.jsonl"
E, P = [], []
for q in sorted(glob.glob(R)):
    for l in open(q):
        j = json.loads(l)
        if "own" in j and j.get("body") == -11.0:
            for post, o in zip(j["post"], j["own"]): E.append(np.asarray(o, float).sum()); P.append(str(post))
E, P = np.array(E), np.array(P)
edge, rate = [0, 20, 40, 80, 160, 1e99], np.array([0, 1 / 17, 7 / 23, 8 / 13, 1])
print(len(E), "people", sorted(set(P)))
for g in (0, 9):
    for T in (5, 10, 15, 30, 60, 120, 240):
        s = E * T / 120 * 10 ** (g / 10); r = rate[np.searchsorted(edge, s, side="right") - 1]
        print(f"gain {g} dB, {T:3d} s:", {k: round(float(r[P == k].mean()), 2) for k in sorted(set(P))})
