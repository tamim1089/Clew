"""Wolf: verdict on the two-person runs up to number 209. Simulated."""
import json, glob, re, numpy as np
exec(open("sim/lab/wolf_two_score.py").read().split("R = [")[0])
src = open("sim/lab/wolf_two_score.py").read(); exec(src[src.index("def kept"):src.index("print(f\"runs")])
A = sorted((json.load(open(f)) for f in glob.glob("docs/debate/agents/wolf/two_*.json")), key=lambda r: r["n"]); A = [r for r in A if r["n"] <= 209]
for name, R in (("random postures", [r for r in A if r["n"] < 200]), ("both standing", [r for r in A if r["n"] >= 200]), ("all", A)):
    print(name, "runs", len(R), "floors")
    for rule in ("none", "20 times", "rhythm"):
        got = {k: [0, 0] for k in ("standing", "sitting", "lying")}; false = near = pairs = lost = 0; true_del = false_del = 0
        for r in R:
            base = match(r, kept(r, "none")); ok = kept(r, rule); u, rest = match(r, ok); false += len(rest)
            near += sum(min(np.hypot(r["found"][y][0] - p[0], r["found"][y][1] - p[1]) for p in (r.get("fan", [99, 99]), r.get("curtain", [99, 99]))) <= 1 for y in rest)
            for x, po in enumerate(r["post"]): got[po][1] += 1; got[po][0] += x in u
            if len(base[0]) == 2: pairs += 1; lost += len(u) < 2
        print(f"  {rule:8s} " + ", ".join(f"{k} {a}/{n}" for k, (a, n) in got.items()) + f" | false {false} = {2 * false / len(R):.2f} a house (within 1 m of fan or curtain {near}) | pairs found {pairs}, lost one {lost}")
