"""Takes the tick away from rows whose owner, after redoing them for 20 m, no longer calls them solved or ruled out, or whose new text has no clean second check.  python3 docs/debate/untick_open.py"""
import json, subprocess
A = json.load(open("/home/hex/ai-bridge/problems_answers.json")); D = json.load(open("/home/hex/ai-bridge/problems_done.json")); n = []
R = set(json.load(open("docs/debate/audit/right_again.json")))   # a fresh blind checker called these RIGHT and recheck.py saw the same text; that is newer than the "second check" column
for i in D:
    if i in A and (A[i]["s"] not in ("solved", "ruled out") or i not in R and (A[i]["k"] in ("weaker", "wrong") or (A[i]["t"].startswith("20 m") and not A[i]["k"]))):
        subprocess.run(["python3", "docs/debate/tick.py", "-" + i, f"redone for 20 m by {A[i]['by']}: now {A[i]['s']}, second check: {A[i]['k'] or 'none yet'}"], check=True, capture_output=True); n.append(i)
print(len(n), "ticks taken away:", *n)
