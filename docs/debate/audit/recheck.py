"""Third round: rows the audit did not call RIGHT and whose text was changed since, still solved or ruled out. Fresh eyes, blind to the old verdict.
  recheck.py              counts them        recheck.py deal N [owners to leave out]    writes sheets R01..RNN        recheck.py tick [--dry]   ticks the rows called RIGHT if the text is still the one that was on the sheet"""
import collections, glob, json, os, random, re, subprocess, sys
sys.path.insert(0, "docs/debate/agents"); B = "/home/hex/ai-bridge/"; H = "docs/debate/audit/"
D = json.load(open(B + "problems_done.json")); A = json.load(open(B + "problems_answers.json")); ID = r"P\d+\.\d+\.\d+"
Q = dict(re.findall(r"^- (P\d+\.\d+\.\d+)[ \t]+(.*)$", open("docs/debate/PROBLEMS.md").read(), re.M))
order = lambda p: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", p)]      # R9 before R44 before R101: the newest verdict wins (until 2026-12-23 20:05 the names were sorted as text)
def sheets(pat):
    return {i: t for p in sorted(glob.glob(H + pat), key=order) for i, t in re.findall(r"^## (P\S+)\n.*\n(Answer .*)$", open(p, encoding="utf-8").read(), re.M)}
def verdicts(pat):
    out = {}
    for p in sorted(glob.glob(H + pat), key=order):
        for l in open(p, encoding="utf-8"):
            x = [y.strip(" *`\n") for y in l.split("|")]
            if re.fullmatch(ID, x[0]) and len(x) > 2: out[x[0]] = (x[1].upper().replace("\u2019", "'"), " | ".join(x[2:]))
    return out
line = lambda i: f"Answer ({A[i]['s']}): {A[i]['t']}"
if sys.argv[1:2] == ["tick"]:
    v, s = verdicts("result_R*.txt"), sheets("sheet_R*.txt"); print(collections.Counter(x[0] for x in v.values()), "| not in yet:", len([i for i in s if i not in v]))
    good = [i for i in s if v.get(i, ("",))[0] == "RIGHT"]; same = [i for i in good if i in A and A[i]["s"] in ("solved", "ruled out") and line(i) == s[i]]
    print(len(same), "to tick; text changed again:", sorted(set(good) - set(same)))
    json.dump(same, open(H + "right_again.json", "w"))
    drop = [i for i in s if i in D and i in v and v[i][0] != "RIGHT"]; print("ticked rows that fail now:", drop)
    for i in drop if "--dry" not in sys.argv else []: subprocess.run(["python3", "docs/debate/tick.py", "-" + i, "third look: does not hold as written, see docs/debate/audit"], check=True, capture_output=True)
    g, w = {**verdicts("result_GEM*.txt"), **verdicts("astra_result_GEM*.txt")}, sheets("sheet_GEM*.txt"); veto = [i for i in same if i in g and g[i][0] not in ("RIGHT", "OWN") and w.get(i) == line(i)]; print("kept off: a stricter checker failed the same words:", len(veto))      # 2026-12-23: 22 of 40 random ticks fell in the hard audit
    same = [i for i in same if i not in D and i not in veto]
    if "--dry" not in sys.argv and same: print(subprocess.run(["python3", "docs/debate/tick_many.py", H + "right_again.json"], capture_output=True, text=True).stdout[-300:])
    sys.exit()
E = {}
for p in glob.glob("docs/debate/agents/*/items.md"):
    for l in open(p, encoding="utf-8"):
        c = [y.strip() for y in l.strip().strip("|").split("|")]
        if re.fullmatch(ID, c[0]) and len(c) > 3 and c[0] in A and A[c[0]]["t"][:50] in l: E[c[0]] = c[-1]
v = {**verdicts("result_[A-D].txt"), **verdicts("result_[0-9]*.txt"), **verdicts("result_R*.txt")}; old = {**sheets("sheet_[A-D].txt"), **sheets("sheet_[0-9]*.txt")}; seen = sheets("sheet_R*.txt")
bad = [i for i in v if v[i][0] != "RIGHT" and i in A]; op = [i for i in bad if A[i]["s"] not in ("solved", "ruled out")]
same = [i for i in bad if i not in op and line(i) == old.get(i)]; new = [i for i in bad if i not in op and i not in same and i not in D and seen.get(i) != line(i)]   # a verdict on a later sheet replaces the earlier one
last = {**old, **seen}; moved = [i for i in D if i in A and i in last and line(i) != last[i]]; lost = [i for i in moved if A[i]["s"] not in ("solved", "ruled out")]   # ticked, but reworded after the last look
new += [i for i in moved if i not in lost and i not in new]; print("ticked but reworded since the last look:", len(moved), "| of those no longer solved, take the tick off:", lost, "| ticked and never on a sheet:", [i for i in D if i not in last][:20])
print(len(bad), "rows failed the audit |", len(op), "now test, hardware or hex |", len(same), "not changed yet |", len(new), "changed, ready to be looked at again")
print("not changed, by owner:", dict(collections.Counter(A[i]["by"] for i in same)))
if sys.argv[1:2] == ["deal"]:
    new = [i for i in new if A[i]["by"] not in sys.argv[3:]]   # owners still at work
    if "all" in sys.argv: new = [i for i in A if A[i]["s"] in ("solved", "ruled out") and (i not in D or i in moved) and last.get(i) != line(i)]   # everything claimed whose present text no blind checker has seen
    if "never" in sys.argv: new = [i for i in A if A[i]["s"] in ("solved", "ruled out") and i not in D and i not in last]   # claimed, never ticked, never on a sheet
    n = int(sys.argv[2]); k0 = len(glob.glob(H + "sheet_R*.txt")); random.seed(20261225 + k0); random.shuffle(new)
    for k in range(n):
        s = new[k::n]; o = [f"# Sheet R{k0 + k + 1:02d}: {len(s)} rows", ""]
        for i in s: o += [f"## {i}", f"Problem: {Q.get(i, '?')}", line(i), f"Source named: {E.get(i, 'none found')}", ""]
        open(f"{H}sheet_R{k0 + k + 1:02d}.txt", "w", encoding="utf-8").write("\n".join(o)); print("sheet", k0 + k + 1, len(s), "rows")
