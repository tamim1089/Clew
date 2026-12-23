"""Writes a blind sheet from repair lists: rows now solved or ruled out, present text only, no hint of the earlier verdict.   deal_list.py <first sheet number> <sheets> repair_C.txt repair_D.txt ..."""
import json, random, re, sys
H = "docs/debate/audit/"; A = json.load(open("/home/hex/ai-bridge/problems_answers.json"))
Q = dict(re.findall(r"^- (P\d+\.\d+\.\d+)[ \t]+(.*)$", open("docs/debate/PROBLEMS.md").read(), re.M))
I = [re.search(r"P\d+\.\d+\.\d+", l)[0] for f in sys.argv[3:] for l in open(H + f) if re.match(r"\W*P\d", l)]
import glob
E = {}
for f in [f"docs/debate/agents/{n.lower()}/items.md" for n in json.load(open("docs/debate/agents/split.json"))]:      # owners only: the old folders people, proof, things hold outdated copies
    for l in open(f):
        x = [y.strip() for y in l.strip().strip("|").split(" | ")]
        if re.fullmatch(r"P\d+\.\d+\.\d+", x[0]) and len(x) > 3: E[x[0]] = x[-1]
go = [i for i in dict.fromkeys(I) if A[i]["s"] in ("solved", "ruled out")]; random.seed(len(go)); random.shuffle(go); k, n = int(sys.argv[1]), int(sys.argv[2])
for j in range(n):
    s = go[j::n]; open(f"{H}sheet_R{k + j}.txt", "w").write("\n".join(f"## {i}\n{Q.get(i, '')}\nAnswer ({A[i]['s']}): {A[i]['t']}\nSource named: {E.get(i, 'none found')}\n" for i in s)); print(f"sheet_R{k + j}", len(s), "of", len(I), "listed")
