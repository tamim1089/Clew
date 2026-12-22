"""Checks a helper's list before anyone else reads it.  python3 docs/debate/agents/validate.py Fox      list what a helper has to do: ... Fox items      status of all: ... all
Row in agents/<name>/items.md:  P6.5.8 | solved | the fact, in plain words, with number and status | evidence: file path, script or URL     Second key in agents/<checker>/check.md:  P6.5.8 | ok | what I opened or reran"""
import json, os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../.."); S = json.load(open(H + "/split.json")); T = dict(re.findall(r"^- (P\d+\.\d+\.\d+) (.+)$", open(H + "/../PROBLEMS.md", encoding="utf-8").read(), re.M)); OK = ("solved", "ruled out", "test", "hardware", "hex")
mine = lambda n: [i for i in T if i.rsplit(".", 1)[0] in S[n]]
def rows(path, k):
    if not os.path.exists(path): return []
    return [[q.strip() for q in l.strip().strip("|").split("|", k - 1)] for l in open(path, encoding="utf-8") if re.match(r"^\|?\s*P\d+\.\d+\.\d+\s*\|", l)]
def look(n):
    R = rows(f"{H}/{n.lower()}/items.md", 4); bad = []; seen = collections.Counter(r[0] for r in R); facts = collections.Counter(r[2] for r in R if len(r) == 4); M = set(mine(n))
    for r in R:
        if len(r) < 4: bad.append(f"{r[0]}: four fields needed"); continue
        i, s, f, e = r
        if i not in M: bad.append(f"{i}: not yours")
        if seen[i] > 1: bad.append(f"{i}: twice")
        if s not in OK: bad.append(f"{i}: status '{s}' is not one of {OK}")
        if len(f) < 25: bad.append(f"{i}: the fact is too short")
        if facts[f] > 1: bad.append(f"{i}: same sentence as another item")
        if s in ("solved", "ruled out"):
            files = [p for p in re.findall(r"[\w./-]+\.(?:py|md|txt|json|jsonl|npz|csv|pdf|png|html)\b", e)]
            if not re.search(r"https?://\S+", e) and not any(os.path.exists(os.path.join(ROOT, p)) or os.path.exists(p) or os.path.exists(f"{H}/{n.lower()}/{p}") for p in files): bad.append(f"{i}: {s} without an existing file or a link")
    return R, bad, [i for i in mine(n) if i not in seen]
if __name__ == "__main__":
    if sys.argv[1] == "all":
        tot = collections.Counter()
        for n in S:
            R, bad, left = look(n); c = collections.Counter(r[1] for r in R if len(r) == 4); tot += c; print(f"{n:6s} {len(R):3d} of {len(mine(n))}", dict(c), "faults", len(bad))
        print("all", dict(tot), "of", len(T))
    elif len(sys.argv) > 2: [print(i, T[i]) for i in mine(sys.argv[1])]
    else:
        R, bad, left = look(sys.argv[1]); print("\n".join(bad[:40])); print(len(R), "rows,", len(bad), "faults,", len(left), "items without a row", left[:12]); print("ALL GOOD" if not bad and not left else "NOT FINISHED")
