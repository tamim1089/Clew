"""Who is heard behind k inner walls, and how far were the detector's marks from the person? Simulated saved results (before the 11:40 repairs, old distances, breathing people).
Walking is scaled from breathing (calculated): 1 s look in place of 60 s = -17.8 dB, whole echo moves in place of 2.5 mm rms (0.47 rad, about 0.22 of the echo) = +6.5 dB."""
import sys, json, glob; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, villa_gen as G
src = open("sim/lab/bee_tracks.py").read(); exec(src[src.index("def inner"):src.index("def path")])
v = G.make(501); D = v["OUT"]["depth"]; S = segs(inner(v), D, D)
def depth(p): return min(int(sum(cross(p[None], np.array(e)[None], [q])[0] for q in S)) for e in ((p[0], -.1), (p[0], D + .1), (-.1, p[1]), (15.1, p[1])))
z = np.load("results/oneside/around/people/v4/cover_G501_0.npz"); P = z["P"]; R = z["R"][0]; mono = R[:, range(32), range(32)]; k = np.array([depth(p) for p in P])
print("spots by walls in front of the best side:", np.bincount(k))
for extra in (0, 10, 20):
    x = mono * 10 ** ((-11.3 + extra) / 10)
    for need in (1, 2, 3):
        ok = (x >= 20).sum(1) >= need; print(f"walker, 1 s, radio +{extra} dB, heard 13 dB over noise from >={need} places: " + "  ".join(f"{q} walls {ok[k == q].mean():.2f} (n {np.sum(k == q)})" for q in np.unique(k)) + f" | all {ok.mean():.2f}")
E = {}
for f in sorted(glob.glob("results/oneside/around/people/v4/*/G501_*.jsonl")):
    for l in open(f):
        d = json.loads(l); F = np.array([q[:2] for q in d["found"]]).reshape(-1, 2)
        for p in d["people"]:
            e = np.hypot(*(F - p).T).min() if len(F) else 99; E.setdefault((d["places"], min(depth(np.array(p)), 3)), []).append(e)
print("breathing person, 60 s, nearest mark to the true spot (v4 detector, G501):")
for key, e in sorted(E.items()):
    e = np.array(e); m = e[e <= 1]; print(f"  {key[0]} places, {key[1]} walls: n {len(e)}, mark within 1 m {np.mean(e <= 1):.2f}, 1 to 3 m {np.mean((e > 1) & (e <= 3)):.2f}; error of the matched: median {np.median(m) if len(m) else np.nan:.2f} m, 90th {np.percentile(m, 90) if len(m) else np.nan:.2f} m")
# per pair of standing place and spot: walls crossed on the straight line
stops = z["stops"]; A = 2.2                                   # stand-off taken as 2.2 m (the saved file holds old distances of 1.6 to 3.3 m)
pos = np.array([(q, -A) if s == 0 else (q, D + A) if s == 1 else (-A, q) if s == 2 else (15 + A, q) for s, q in stops])
K = np.array([[min(int(sum(cross(p[None], c[None], [w])[0] for w in S)), 3) for c in pos] for p in P]); table = {}
for extra in (0, 20):
    x = mono * 10 ** ((-11.3 + extra) / 10)
    print(f"walker, 1 s, radio +{extra} dB, one place to one spot, heard 13 dB over noise: " + "  ".join(f"{q} walls {np.mean(x[K == q] >= 20):.2f} (n {np.sum(K == q)}, median {10 * np.log10(np.median(x[K == q])):.0f} dB)" for q in range(4)))
    table[extra] = [x[K == q] for q in range(4)]
import pickle; pickle.dump(table, open(sys.argv[1], "wb"))
