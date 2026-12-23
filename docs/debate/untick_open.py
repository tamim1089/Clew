"""Takes the tick away from rows whose owner, after redoing them for 20 m, no longer calls them solved or ruled out.  python3 docs/debate/untick_open.py"""
import json, subprocess
A = json.load(open("/home/hex/ai-bridge/problems_answers.json")); D = json.load(open("/home/hex/ai-bridge/problems_done.json")); n = []
for i in D:
    if i in A and "20 m:" in A[i]["t"][:12] and A[i]["s"] not in ("solved", "ruled out"):
        subprocess.run(["python3", "docs/debate/tick.py", "-" + i, f"redone for 20 m by {A[i]['by']}: now {A[i]['s']}"], check=True, capture_output=True); n.append(i)
print(len(n), "ticks taken away:", *n)
