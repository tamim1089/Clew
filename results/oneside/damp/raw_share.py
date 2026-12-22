"""Share of real inner wall metres per floor by their best view (any side, any antenna height) in the raw scans (raw_level.py output). Simulated.
seen: 13 dB or more over the noise. lift10 / lift20: gets there with 10 / 20 dB less noise. Usage: raw_share.py <folder> <villa> ..."""
import sys, json, glob, os, numpy as np
for v in sys.argv[2:]:
    B = {}; n = 0
    for p in glob.glob(f"{sys.argv[1]}/{v}_*.json"):
        d = json.load(open(p)); n += 1
        for r in d["R"]: k = (r["w"], r["a"]); s = 10 * np.log10(r["S"] / r["N"] + 1e-12); c = 10 * np.log10(r["S"] / r["C95"] + 1e-12) if r["C95"] else 99; B.setdefault(k, []).append((s, c))
    for f in "gf":
        q = [max(x) for k, x in B.items() if k[0][0] == f]
        if not q: continue
        s = np.array([x[0] for x in q]); c = np.array([max(y[1] for y in B[k] if y[0] > 13) if max(B[k])[0] > 13 else -99 for k in B if k[0][0] == f]); e = [13, 3, -7]
        print(v, "damp", d["damp"], "floor", "ground" if f == "g" else "upper", f"maps {n}, {len(s)} m: seen {np.mean(s >= 13):.2f} (over 95 % of other echoes {np.mean(c > 0):.2f}); lift10 {np.mean(s >= 3):.2f}; lift20 {np.mean(s >= -7):.2f}; lift30 {np.mean(s >= -17):.2f}")
