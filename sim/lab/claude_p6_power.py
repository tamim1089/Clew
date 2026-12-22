"""P6: what limits us if people are heard with 25 mW at 2400 to 2483.5 MHz in place of 1 microwatt from 1.6 to 4.8 GHz?
All input is simulated or calculated. 1) Still echo at 1.0 m in that band, whole and after sorting by distance (Hann). 2) Share of people found from the saved echoes (32 places, 120 s, old distances),
with more power and with a leftover noise that grows with the still echo, S in dBc/Hz at breathing speed. PYTHONPATH=sim:sim/lab taskset -c 0 .venv/bin/python sim/lab/claude_p6_power.py"""
import glob, json, sys, numpy as np
R = "/home/hex/Clew/results/"; db = lambda x: 10 * np.log10(x)
for side in ("east", "west"):
    for kind in ("none", "noext"):
        d = np.load(R + f"neon/raw_hollow_G502_{side}_d100_{kind}_fb40.npz"); H, f = d["H_hollow"], d["freqs"]; H = H.reshape(-1, len(f)) if H.shape[-1] == len(f) else np.moveaxis(H, int(np.argmax([s == len(f) for s in H.shape])), -1).reshape(-1, len(f))
        b = (f >= 2.4e9) & (f <= 2.4835e9); h = H[:, b]; w = np.hanning(b.sum() + 2)[1:-1]; w = w / w.sum(); r = np.arange(0, 9, .25); S = np.exp(4j * np.pi * np.outer(f[b], r) / 299792458.0) * w[:, None]; p = np.abs(h @ S) ** 2
        t = np.median(p.max(1)); print(side, kind, "tones", b.sum(), "| still echo, median", round(db(np.median((np.abs(h) ** 2).mean(1))), 1), "dB | left at 3 4 5 6 8 m against the peak:", *[round(float(db(np.median(p[:, int(q / .25)]) / t)), 1) for q in (3, 4, 5, 6, 8)])
E0, P = [], []
for q in sorted(glob.glob(R + "oneside/around/people/v4/s3/echo/own_*.jsonl")):
    for l in open(q):
        j = json.loads(l)
        if "own" not in j or j.get("body") != -11.0: continue
        for post, o in zip(j["post"], j["own"]): E0.append(np.asarray(o, float).ravel()); P.append(str(post))
print(len(E0), "people", {k: P.count(k) for k in set(P)}, "places", set(len(e) for e in E0))
edge, rate = [0, 20, 40, 80, 160, 1e99], [0, 1 / 17, 7 / 23, 8 / 13, 1]
def share(k, g, S):
    G = 10 ** (g / 10); n = 1 + G * 10 ** ((S + 90) / 10); s = np.array([e.sum() * G / n for e, p in zip(E0, P) if p == k]); return float(np.mean([rate[np.searchsorted(edge, x, side="right") - 1] for x in s]))
K = sorted(set(P))
for g, S in [(0, -999), (5, -999), (10, -999), (20, -999), (30, -999), (44, -999), (44, -90), (44, -100), (44, -110), (44, -120), (44, -130), (44, -140)]: print(f"power {g:3d} dB, leftover {S:5d} dBc/Hz:", {k: round(share(k, g, S), 2) for k in K})
