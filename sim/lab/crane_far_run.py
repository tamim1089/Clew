"""One far file: A, B and C on both floors with the walls-cut and moved-wall controls (rules frozen in crane_far_score.py and crane_far_c.py), rule C's lines as a mark file, scratch copy deleted. Simulated.
  ... crane_far_run.py results/neon/raw_hollow_<house>_<side>_far20_<tag>.npz"""
import sys, os, json, glob, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_far_c as R
assert hashlib.sha256(open("sim/lab/crane_far_score.py", "rb").read()).hexdigest()[:16] == "2ba92d181a17e726" and hashlib.sha256(open("sim/lab/crane_far_c.py", "rb").read()).hexdigest()[:16] == "09fa4ab3cf182ec5"
f = sys.argv[1]; q = R.load(f); name = f"{q['h']} {q['side']} {q['kind']}"
for rule in "ABC":
    M = R.lines(q, rule); s, w, t, d = R.score(q, M); m = [R.score(q, M, z)[0] for z in (1., 2.5)]
    print(f"{name} {rule}: shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m | walls moved 1.0 m {m[0]:.2f}, 2.5 m {m[1]:.2f} | walls cut: {len(R.lines(q, rule, cut=R.walls_cut(q)))*.1:.1f} m drawn", flush=True)
# marks of rule C: runs of neighbouring lanes at one depth, depth counted from the face that was looked at
runs = []
for k, p in sorted((int(k), float(q["deep"] - p if q["flip"] else p)) for k, p in R.lines(q, "C")):
    r = next((r for r in runs if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1), None)
    if r: r.append((k, p))
    else: runs.append([(k, p)])
floor = dict(low="ground", drone="upstairs").get(q["kind"].split("_")[0], "not known")
marks = [dict(k="wall", look=q["side"], depth=round(float(np.median([p for _, p in r])), 2), u0=round(float(q["u"][r[0][0]] - .05), 2), u1=round(float(q["u"][r[-1][0]] + .05), 2), floor=floor) for r in runs]
out = f"docs/debate/agents/crane/far_marks_{q['h']}_{q['side']}_{q['kind']}.json"; json.dump(marks, open(out, "w")); print(f"{len(marks)} marks -> {out}")
for p in glob.glob(f"/tmp/claude-1000/s/314614984985/scratchpad/late_{os.path.basename(f)}"): os.remove(p)
