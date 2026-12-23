"""Puts the scan queue in the order of how many checklist rows each scan settles (rows that already have a tick or a final answer do not count). Lines with ! and the first KEEP lines stay in front.
  python3 tools/colab/order_queue.py <queue.txt> <keep n>"""
import re, sys, glob, json, collections
f, keep = sys.argv[1], int(sys.argv[2]); L = [l.strip() for l in open(f, encoding="utf-8") if l.strip()]; A = json.load(open("/home/hex/ai-bridge/problems_answers.json", encoding="utf-8"))
W = [(set(i for i in re.findall(r"P\d+\.\d+\.\d+", l) if A.get(i, {}).get("s") == "test"), l) for p in glob.glob("docs/debate/mass/want_*.txt") for l in open(p, encoding="utf-8")]
def rows(q):
    w = q.split(); v = [x for x in w[2:] if x not in ("low", "drone", "over", "over2", "aim")]; R = set()
    for ids, l in W:
        if not ids or not re.search(rf"\b{w[1]}\b", l): continue
        if v and not all(re.search(rf"(?<![\w]){re.escape(x)}(?![\w])", l) for x in v): continue
        if not v and not re.search(r"\bbase\b|plain|no change", l) and q not in l: continue
        if "drone" in w and not re.search(r"drone|4\.5|6\.0", l): continue
        R |= ids
    return R
head, rest = L[:keep], L[keep:]; bang = [l for l in rest if l[0] in "!#"]; rest = [l for l in rest if l[0] not in "!#"]; N = {q: rows(q) for q in rest}; out = []; done = set()
while rest:                                                   # the scan that adds the most rows not yet covered comes next
    q = max(rest, key=lambda q: (len(N[q] - done), len(N[q]))); out.append(q); print(f"{len(N[q] - done):3d} new, {len(N[q]):3d} in all  {q}"); done |= N[q]; rest.remove(q)
open(f, "w", encoding="utf-8").write("\n".join(head + bang + out) + "\n"); T = {i for i, a in A.items() if a["s"] == "test"}; print(len(done), "of", len(T), "open test rows get an answer from this queue")
