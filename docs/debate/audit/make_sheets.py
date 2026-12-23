"""Second audit: every ticked row that was not on sheets A to D, dealt out at random to 15 sheets. Usage: make_sheets.py"""
import glob, json, random, re
B = "/home/hex/ai-bridge/"; D = json.load(open(B + "problems_done.json")); A = json.load(open(B + "problems_answers.json"))
Q = dict(re.findall(r"^- (P\d+\.\d+\.\d+)[ \t]+(.*)$", open("docs/debate/PROBLEMS.md").read(), re.M)); E = {}
for p in glob.glob("docs/debate/agents/*/items.md"):
    for l in open(p, encoding="utf-8"):
        c = [y.strip() for y in l.strip().strip("|").split("|")]
        if re.fullmatch(r"P\d+\.\d+\.\d+", c[0]) and len(c) > 3 and c[0] in A and A[c[0]]["t"][:50] in l: E[c[0]] = c[-1]
seen = {i for n in "ABCD" for i in re.findall(r"^## (P\S+)", open(f"docs/debate/audit/sheet_{n}.txt").read(), re.M)}
ids = sorted(i for i in D if i in A and i not in seen); random.seed(20261224); random.shuffle(ids)
for k in range(15):
    s = ids[k::15]; o = [f"# Audit sheet {k + 1:02d}: {len(s)} ticked rows", ""]
    for i in s: o += [f"## {i}", f"Problem: {Q.get(i, '?')}", f"Answer ({A[i]['s']}): {A[i]['t']}", f"Source named: {E.get(i, 'none found')}", ""]
    open(f"docs/debate/audit/sheet_{k + 1:02d}.txt", "w").write("\n".join(o))
print(len(ids), "rows,", sum(i not in E for i in ids), "without a source,", sum(i not in Q for i in ids), "without a question")
