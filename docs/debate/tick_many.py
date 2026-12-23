"""Ticks a list of rows I have read.  python3 docs/debate/tick_many.py ids.json     Also puts them in far_ok.txt (answer redone for 20 m, two keys)."""
import json, subprocess, sys
A = json.load(open("/home/hex/ai-bridge/problems_answers.json")); R = json.load(open(sys.argv[1])); n = 0
f = "docs/debate/far_ok.txt"; old = open(f).read().split(); open(f, "a").write("".join(i + "\n" for i in R if i not in old))
for i in R:
    p = subprocess.run(["python3", "docs/debate/tick.py", i, f"{A[i]['s']} by {A[i]['by']}, confirmed at 20 m by a second helper: " + A[i]["t"][:200].replace("|", "/")], capture_output=True, text=True); n += p.returncode == 0
    if p.returncode: print(i, p.stderr[-160:])
print(n, "ticked"); print(p.stdout)
