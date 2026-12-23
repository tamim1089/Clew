"""Puts every helper's answer on the problems page (problems_answers.json, read by problems.html).  python3 docs/debate/agents/publish.py        once      ... publish.py ready   lists rows with two keys that have no tick yet
Two keys: the owner says solved or ruled out, and another helper's check.md says ok for that item.  No tick is set here."""
import glob, json, os, re, sys, time
from validate import H, S, T, OK, rows
SETTLED = {"P1.10.1", "P1.10.2", "P1.10.19"}          # objected to, then repaired, then confirmed by another checker (read by Claude)
own = {s: n for n, L in S.items() for s in L}; A, keys = {}, {}
for p in sorted(glob.glob(H + "/*/check.md")):
    who = os.path.basename(os.path.dirname(p))
    for r in rows(p, 3):
        if len(r) == 3 and r[1].lower() in ("ok", "weaker", "wrong"): keys.setdefault(r[0], []).append((who, r[1].lower(), r[2]))
for n in S:
    for r in rows(f"{H}/{n.lower()}/items.md", 4):
        if len(r) == 4 and r[1] in OK and own.get(r[0].rsplit(".", 1)[0]) == n:
            k = [q for q in keys.get(r[0], []) if q[0] != n.lower()]; re_ = [j for j, q in enumerate(k) if q[1] == "ok" and q[2].lower().startswith("recheck:")]
            w = [] if re_ else [q for q in k if q[1] != "ok"]          # "ok | recheck: ..." = somebody read the row again after its repair, older doubts are settled
            if re.match(r"20 m", r[2]):                                # text rewritten for 20 m: only a check of that text counts ("recheck: 20 m"), each checker's last word, and an objection stands until that checker clears it
                last = {q[0]: q for q in k if re.match(r"recheck: ?20 m(?!,? none)", q[2], re.I)}; k = list(last.values()); w = [q for q in k if q[1] != "ok"]
                if r[0] in SETTLED and any(q[1] == "ok" for q in k): w = []
            A[r[0]] = dict(s=r[1], t=r[2], by=n, k="ok" if k and not w else w[0][1] if w else "", n=w[0][2] if w else "")
HOLD = json.load(open(H + "/hold.json", encoding="utf-8")); held = lambda i: "" if i == "P10.1.11" else HOLD.get(i) or HOLD.get(i.rsplit(".", 1)[0] + ".") or ""
for i, a in A.items():
    if a["k"] == "ok" and held(i): a["k"], a["n"] = "hold", held(i)
out = "/home/hex/ai-bridge/problems_answers.json"; open(out + ".new", "w", encoding="utf-8").write(json.dumps(A, ensure_ascii=False)); os.replace(out + ".new", out)
if sys.argv[1:] == ["far"]:      # rows redone for 20 m: the owner's text says "20 m" and another helper wrote "ok | recheck: 20 m ..."; not yet read by me (far_ok.txt)
    f = H + "/../far_ok.txt"; seen = set(re.findall(r"P\d+\.\d+\.\d+", open(f).read())) if os.path.exists(f) else set()
    [print(i, "|", a["s"], "|", a["by"], "|", a["t"], "|| check by", q[0], q[2][:160]) for i, a in A.items() for q in keys.get(i, []) if "20 m" in a["t"] and q[1] == "ok" and re.match(r"recheck: ?20 m(?!,? none)", q[2], re.I) and q[0] != a["by"].lower() and i not in seen and a["s"] in ("solved", "ruled out")]
elif sys.argv[1:] == ["ready"]:
    done = json.load(open("/home/hex/ai-bridge/problems_done.json", encoding="utf-8")); [print(i, "|", a["s"], "|", a["by"], "|", a["t"]) for i, a in A.items() if a["k"] == "ok" and a["s"] in ("solved", "ruled out") and i not in done]
else: print(time.strftime("%T"), len(A), "answers on the page,", sum(a["k"] == "ok" for a in A.values()), "with two keys")
