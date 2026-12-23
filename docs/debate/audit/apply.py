"""Take the tick off every row an auditor did not call RIGHT, and list the findings per owner. Usage: apply.py [--dry]"""
import collections, glob, json, os, re, subprocess, sys
B = "/home/hex/ai-bridge/"; D = json.load(open(B + "problems_done.json")); A = json.load(open(B + "problems_answers.json"))
V = ("RIGHT", "WRONG", "TOO STRONG", "NOT ANSWERED", "CAN'T TELL"); c = collections.Counter(); own = collections.defaultdict(list); off = []; bad = []; miss = []
for p in sorted(glob.glob("docs/debate/audit/result_[0-9]*.txt")):
    n = re.search(r"_(\d+)", p)[1]; got = {}
    for l in open(p, encoding="utf-8"):
        x = [y.strip(" *`") for y in l.split("|")]
        if not re.fullmatch(r"P\d+\.\d+\.\d+", x[0]) or len(x) < 3: continue
        v = x[1].upper().replace("\u2019", "'")
        if v not in V: bad.append((n, x[0], x[1][:30])); continue
        got[x[0]] = (v, " | ".join(x[2:]))
    sheet = re.findall(r"^## (P\S+)", open(f"docs/debate/audit/sheet_{n}.txt").read(), re.M); miss += [i for i in sheet if i not in got]
    for i, (v, w) in got.items():
        c[v] += 1
        if v != "RIGHT": own[A[i]["by"]].append(f"{i} | {v} | {w}"); off += [i] if i in D else []
for n in "AC":   # first audit: these two sheets go to the owners with this round, B and D went out before
    for l in open(f"docs/debate/audit/result_{n}.txt", encoding="utf-8"):
        x = [y.strip() for y in l.split("|")]
        if x[0] in A and len(x) > 2 and x[1] != "RIGHT": own[A[x[0]]["by"]].append(f"{x[0]} | {x[1]} | " + " | ".join(x[2:]))
t = sum(c.values()); print(t, "rows in:", dict(c), "| not in yet:", len(miss), "| unreadable verdicts:", bad)
os.makedirs("docs/debate/audit/fix", exist_ok=True)
for o, L in own.items(): open(f"docs/debate/audit/fix/{o}.txt", "w").write("\n".join(L) + "\n")
print("per owner:", {o: len(L) for o, L in sorted(own.items(), key=lambda z: -len(z[1]))}); print("ticks to take off:", len(off))
if "--dry" not in sys.argv:
    for i in off: subprocess.run(["python3", "docs/debate/tick.py", "-" + i, "second audit: does not hold as written, see docs/debate/audit"], check=True, capture_output=True)
