"""Takes the ticks away from rows a blind checker called WRONG, TOO STRONG or NOT ANSWERED, in one go, and writes the work list for the owners.   untick_audit.py [--dry]
Rows whose answer was changed after the sheet was printed are left alone and listed."""
import glob, json, os, re, subprocess, sys, collections
H = "docs/debate/audit/"; W = "/home/hex/astra_work/"; A = json.load(open("/home/hex/ai-bridge/problems_answers.json")); D = set(json.load(open("/home/hex/ai-bridge/problems_done.json")))
sheet = {}
for p in glob.glob(H + "sheet_GEM*.txt"):
    for i, t in re.findall(r"^## (P\S+)\n.*\n(Answer .*)$", open(p, encoding="utf-8").read(), re.M): sheet[i] = t
V = {}
for p in sorted(glob.glob(H + "result_GEM*.txt") + glob.glob(H + "astra_result_GEM*.txt") + glob.glob(W + "astra_result_GEM*.txt")):
    for l in open(p, encoding="utf-8"):
        x = [y.strip(" *`\n") for y in l.split("|")]
        if re.fullmatch(r"P\d+\.\d+\.\d+", x[0]) and len(x) > 2: V[x[0]] = (x[1].upper(), " | ".join(x[2:]))
n = collections.Counter(v[0] for v in V.values()); print("checked", len(V), dict(n)); out, todo, changed = 0, [], []
for i, (v, why) in sorted(V.items()):
    if v == "RIGHT": continue
    a = A.get(i, {}); same = i in sheet and sheet[i].split("): ", 1)[-1].strip() == str(a.get("t", "")).strip()
    todo.append(f"{i} | {v} | {'same text' if same else 'text changed since'} | {why}")
    if v.startswith("CANNOT") or i not in D: continue
    if not same: changed.append(i); continue
    out += 1
    if "--dry" not in sys.argv: subprocess.run([sys.executable, "docs/debate/tick.py", "-" + i, f"blind audit of 23 December: {v}: {why[:160]}"], check=True, capture_output=True)
open(H + "audit_todo.txt", "w", encoding="utf-8").write("\n".join(todo) + "\n"); print("unticked", out, "| text changed since, left:", len(changed), "| work list:", len(todo), "rows in", H + "audit_todo.txt")
