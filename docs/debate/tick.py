"""Tick a solved item on the problems page.  python3 docs/debate/tick.py P2.4.3 "what settled it"     take a tick back: python3 docs/debate/tick.py -P2.4.3 "why"     no arguments: only refresh the page data"""
import json, os, re, sys, time
here = os.path.dirname(os.path.abspath(__file__)); D = here + "/done.txt"; ids = set(re.findall(r"^- (P\d+\.\d+\.\d+) ", open(here + "/PROBLEMS.md", encoding="utf-8").read(), re.M)); L = open(D, encoding="utf-8").read().splitlines()
if len(sys.argv) > 1:
    i, why = sys.argv[1].lstrip("-"), (sys.argv[2] if len(sys.argv) > 2 else "").strip(); assert i in ids, f"{i} is not on the list"; assert why, "say what settled it"
    L = [l for l in L if not l.startswith(i + " |")]
    if sys.argv[1][0] != "-": L.append(f"{i} | {why}")
    open(here + "/done_log.txt", "a", encoding="utf-8").write(f"{time.strftime('%F %T')} {sys.argv[1]} | {why}\n")
rows = dict([p.strip() for p in l.split("|", 1)] for l in L if l.startswith("P")); bad = [i for i in rows if i not in ids]; assert not bad and len(rows) == sum(l.startswith("P") for l in L), bad or "an item is there twice"
key = lambda i: [int(q) for q in i[1:].split(".")]
open(D, "w", encoding="utf-8").write("\n".join([l for l in L if l.startswith("#")] + [f"{i} | {rows[i]}" for i in sorted(rows, key=key)]) + "\n")
out = "/home/hex/ai-bridge/problems_done.json"; open(out + ".new", "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False)); os.replace(out + ".new", out); print(len(rows), "of", len(ids), "solved")
import csv      # ticks whose answer hangs on the old standing place (1 m from the wall or inside the garden) don't count until redone; far_ok.txt lists the redone ones, one id a line
f = here + "/agents/finch/far_sort.csv"; ok = set(re.findall(r"P\d+\.\d+\.\d+", open(here + "/far_ok.txt").read())) if os.path.exists(here + "/far_ok.txt") else set()
near = [r["id"] for r in csv.DictReader(open(f, encoding="utf-8")) if r["letter"] == "R" and r["id"] in rows and r["id"] not in ok] if os.path.exists(f) else []
o = "/home/hex/ai-bridge/problems_near.json"; open(o + ".new", "w").write(json.dumps(near)); os.replace(o + ".new", o); print(len(rows) - len(near), "hold for 20 m,", len(near), "must be redone")
