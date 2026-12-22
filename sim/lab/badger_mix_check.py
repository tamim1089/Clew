"""Badger. Takes the 72 pole-window pairs out of a full G502 west scan and holds them against the card runs of the same window. Simulated.
PASS LINE, frozen 2026-12-23 00:12, before the mix scan exists. Per metre of depth, power mean per pair of the complex difference,
in dB under the house face's echo. Reference: 0.5 in each of 3 turns (even_check "3 others"; it shares no turn with the mix).
  PASS: mix minus reference is -35 dB or lower in every metre from 0.6 to 8 m and -32 dB or lower from 8 to 10 m,
        and mix minus the 0.8 run is above -60 dB somewhere (so the 0.5 turn did take effect).
  Anything else: OFF, tell Claude at once.
  python sim/lab/badger_mix_check.py [scan .npz]"""
import sys, numpy as np
from scipy.signal.windows import blackmanharris
F = sys.argv[1] if len(sys.argv) > 1 else "results/neon/raw_hollow_G502_west_far20_pole_aim.npz"
s = np.load(F); a = np.load("results/neon/even_check.npz"); b = np.load("results/neon/share_check.npz")
tx, rx, f, dist = (b[f"pole|{q}"] for q in ("tx", "rx", "freqs", "dist"))
W = np.c_[tx, rx].astype(float); S = np.c_[s["tx"], s["rx"]].astype(float); k = [int(np.argmin(np.abs(S - q).max(1))) for q in W]
assert len(set(k)) == len(W) and np.abs(S[k] - W).max() < 1e-3, "the window's places are not in this scan"
assert np.allclose(a["pole|tx"], tx) and np.allclose(a["pole|rx"], rx) and np.allclose(s["freqs"], f) and abs(float(s["dist"]) - float(dist)) < 1e-6
R = {"mix (from scan)": s["H_hollow"][k], "0.5, 3 turns": a["pole|3 others|H"], "0.5, 2 turns": a["pole|base|H"], "0.8, 2 turns": b["pole|base|H"]}
w = blackmanharris(len(f)); w /= w.mean(); n = 8192; dL = 299792458. / (n * (f[1] - f[0])); Z = np.arange(-.3, 12., .02)
i = ((np.sqrt((rx[:, 0] - tx[:, 0])**2 + (rx[:, 2] - tx[:, 2])**2 + (2 * float(dist))**2)[:, None] + 2 * Z[None]) / dL % n).astype(int) % n
prof = lambda H: (np.abs(np.take_along_axis(np.fft.ifft(H * w, n=n, axis=1), i, 1))**2).mean(0)
face = prof(R["0.5, 3 turns"])[(Z >= -.15) & (Z <= .25)].max(); M = [(max(.6, q), q + 1) for q in range(12)]
row = lambda H: np.array([10 * np.log10(prof(H)[(Z >= lo) & (Z < hi)].max() / face + 1e-30) for lo, hi in M])
say = lambda name, v: print(f"{name:34}" + " ".join(f"{q:5.0f}" for q in v))
print("scan", F.split("/")[-1], {q: s[q].item() for q in s.files if s[q].ndim == 0})
print("depth from, m".ljust(34) + " ".join(f"{lo:5g}" for lo, _ in M))
for name, H in R.items(): say("level " + name, row(H))
mix = R["mix (from scan)"]
d = {name: row(mix - H) for name, H in R.items() if name != "mix (from scan)"}
for name, v in d.items(): say("mix minus " + name, v)
say("yardstick: 0.5 two minus three", row(R["0.5, 2 turns"] - R["0.5, 3 turns"]))
v = d["0.5, 3 turns"]; limit = np.array([-35. if lo < 8 else -32. for lo, _ in M]); judged = np.array([lo < 10 for lo, _ in M])
bad = [f"{lo:g} m {q:.0f}" for (lo, _), q, l, j in zip(M, v, limit, judged) if j and q > l]; took = d["0.8, 2 turns"].max() > -60
print("VERDICT:", "PASS" if not bad and took else "OFF", "| over the line:", bad or "nothing", "| 0.5 turn took effect:", bool(took))
