"""Gecko: wet outer wall as an extra loss on every saved echo (two-way dB), 120 s a place. Calculated from simulated echoes."""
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
for g in (0, -2, -6, -16):
    for T in (120,):
        s = E * T / 120 * 10 ** (g / 10); r = rate[np.searchsorted(edge, s, side="right") - 1]
        print(f"gain {g} dB, {T:3d} s:", {k: round(float(r[P == k].mean()), 2) for k in sorted(set(P))})
