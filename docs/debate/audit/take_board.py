"""Puts finished rows (ID | status | answer | source, one a line) into the owner's list.  take_board.py file ...   then publish.py, deal_list.py for a blind sheet, recheck.py tick. Sets no tick; a changed text loses its tick at the next check."""
import json, re, sys
P = "docs/debate/agents/"; own = {s: n.lower() for n, L in json.load(open(P + "split.json")).items() for s in L}; OK = ("solved", "ruled out", "test", "hardware", "hex"); done = []
for f in sys.argv[1:]:
    for l in open(f, encoding="utf-8"):
        x = [y.strip(" *`\n") for y in l.strip().strip("|").split("|")]
        if not re.fullmatch(r"P\d+\.\d+\.\d+", x[0]): continue
        x[1:2] = [x[1].lower()] if len(x) > 1 else []
        if len(x) != 4 or x[1] not in OK or not 25 <= len(x[2]) <= 520 or not x[3]: print("left out, form:", l[:90].strip()); continue
        if re.search(r"G4[0-3]\d|G440", x[2]): print("left out, names a final house:", x[0]); continue
        p = P + own[x[0].rsplit(".", 1)[0]] + "/items.md"; t = open(p, encoding="utf-8").read(); new = "| " + " | ".join(x) + " |"
        t2, n = re.subn(rf"^\|?\s*{re.escape(x[0])}\s*\|.*$", lambda m: new, t, flags=re.M)
        if n != 1: print("left out, found", n, "times:", x[0]); continue
        open(p, "w", encoding="utf-8").write(t2); done.append(x)
print(len(done), "rows put in:", {s: sum(x[1] == s for x in done) for s in OK}); open("docs/debate/audit/repair_board.txt", "w").write("\n".join(x[0] + " |" for x in done) + "\n")
