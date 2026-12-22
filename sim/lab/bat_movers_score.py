"""Bat: one command for the movers run. Usage: python bat_movers_score.py <folder with marks.jsonl and slow.npz>
Without the shift rule: the card's own table. With it: a "person" mark stays "person" only if it shifts, else "maybe". The run's marks are not tied to the 8 places kept in slow.npz,
so with = (without) x (share of that thing's place records that shift, bat_shift.py score, frozen). Fixed 22:50 before any result file was on this machine."""
import os, sys, json, re, subprocess, numpy as np
d = sys.argv[1]; R = [json.loads(l) for l in open(f"{d}/marks.jsonl")]; here = os.path.dirname(os.path.abspath(__file__)); share = {}
if os.path.exists(f"{d}/slow.npz"):
    o = subprocess.run([sys.executable, f"{here}/bat_shift.py", "score", f"{d}/slow.npz"], capture_output=True, text=True, check=True).stdout
    share = {m[1]: int(m[2]) / 100 for m in re.finditer(r"^(\S+)\s+false shift in\s+(\d+) %", o, re.M)}
else: print("NO slow.npz: scored without the shift rule only")
print("Simulated, G502, 120 s records, 20 s blocks. Kill: over 0.39 false person marks per run.\n\n| thing | runs | without rule | share shifting | with rule | found, without | found, with |\n|---|---|---|---|---|---|---|")
for k in dict.fromkeys(q["thing"] for q in R):
    q = [x for x in R if x["thing"] == k]; f = np.mean([x["false"] for x in q]); s = share.get(k); pose = q[0]["group"] == "pose"; fd = np.mean([bool(x["found"]) for x in q]) if pose else None
    w = lambda v: "not known" if s is None else f"{v * s:.2f}"
    print(f"| {k} | {len(q)} | {f:.2f}{' KILL' if f > .39 else ''} | {'not known' if s is None else f'{s:.2f}'} | {w(f)}{' KILL' if s is not None and f * s > .39 else ''} | {'-' if fd is None else f'{fd:.2f}'} | {'-' if fd is None else w(fd)} |")
