"""Splits of the 20 m score on the aimed G502 scans (rule C through crane_far_v4, nothing set here), and the picture of lines beside the true walls. Simulated, practice house."""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, crane_far_v4 as F
V, R = F.V, F.R; long_, short, near, deep, miss = (np.zeros(2) for _ in range(5)); fig, ax = plt.subplots(2, 1, figsize=(11, 8))
for row, side in enumerate(("west", "front")):
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"); M = [(k, p) for k, p in R.lines(q, "C") if not V.unseen_depth(q, V.from_face(q, p))]
    got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    hit = lambda k, z: any(abs(p - z) <= .2 for p in got.get(k, []))
    for i, w in enumerate(q["W"]):
        lanes = [k for k, x in enumerate(q["u"]) if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0] and not V.unseen_depth(q, V.from_face(q, w["at"]))]
        if not lanes: continue
        h = np.array([sum(hit(k, w["at"]) for k in lanes), len(lanes)]) * 1.; d = V.from_face(q, w["at"]); L = w["b"] - w["a"]
        (long_ if L > 3 else short).__iadd__(h); (near if d < 8 else deep).__iadd__(h)
        print(f"{side} wall {i}: {d:.1f} m behind the face, {L:.1f} m long, {'upstairs' if w['z'][0] > 3 else 'ground'}: shown {h[0] * .1:.1f} of {h[1] * .1:.1f} m")
    strict = np.mean([not any(abs(z - p) <= .3 for z in R.places(q)[k]) for k, p in M])
    free = np.mean([not any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w in q["W"]) for k, p in M])
    s = R.score(q, M)[0]; print(f"{side}: shown {s:.2f}; wrong with lines across doorways counted wrong {strict:.2f}, forgiven {free:.2f}")
    a = ax[row]
    for w in q["W"]: a.plot([w["a"], w["b"]], [V.from_face(q, w["at"])] * 2, color="#1f4e99" if w["z"][0] < 3 else "#d98c00", lw=2)
    a.plot([q["u"][k] for k, p in M], [V.from_face(q, p) for k, p in M], "s", ms=3, color="black"); a.set_title(f"{side}: true walls (blue ground, orange upstairs, doorways not cut) and drawn marks (black)"); a.set_ylabel("m behind the face"); a.set_xlabel("m along the walk"); a.invert_yaxis()
for n, h in (("walls over 3 m", long_), ("walls 3 m or less", short), ("under 8 m behind the face", near), ("8 m or deeper", deep)): print(f"{n}: shown {h[0] / max(h[1], 1):.2f} of {h[1] * .1:.1f} m (counted wall by wall)")
fig.tight_layout(); fig.savefig("docs/debate/agents/crane/far_walls_vs_truth.png", dpi=90)
