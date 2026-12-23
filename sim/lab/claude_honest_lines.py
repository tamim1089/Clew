"""Astra's objection (12:41): crane_over.union joins two men's lines within 0.3 m and keeps whichever lies nearer the TRUE wall, so the score peeks. Here the plan is joined first, without the truth: lines of the two men within 0.3 m in one lane become ONE line at the middle (nearest pairs first),
then each drawn line may explain one wall only. Printed beside the old count, for rule C and for Raven's frozen reader, seen houses, stored two-man scans (simulated).   slot.sh .venv/bin/python sim/lab/claude_honest_lines.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
import crane_over as O
src = open("sim/lab/raven_reader.py").read().split("files = [x for x")[0]; RR = {}; exec(compile(src, "raven_reader", "exec"), RR)
def pairs(A, B, tol):
    out, ua, ub = [], set(), set()
    for d, i, j in sorted((abs(a - b), i, j) for i, a in enumerate(A) for j, b in enumerate(B) if abs(a - b) <= tol + 1e-9):
        if i not in ua and j not in ub: out.append((i, j)); ua.add(i); ub.add(j)
    return out
def joined(sides):
    lanes = {}
    for n, (q, M) in enumerate(sides):
        for k, p in M: lanes.setdefault(k, ([], []))[n].append(p)
    D = {}
    for k, (A, B) in lanes.items():
        P = pairs(A, B, .3); D[k] = [(A[i] + B[j]) / 2 for i, j in P] + [a for i, a in enumerate(A) if i not in {x for x, _ in P}] + [b for j, b in enumerate(B) if j not in {y for _, y in P}]
    return D
def honest(sides, shift=0.):
    q0 = sides[0][0]; T = O.R.places(dict(q0, W=O.walls(q0, O.G)), shift); D = joined(sides); hit = wrong = judged = 0
    for k, w in enumerate(T):
        d = D.get(k, []); seen = [z for z in w if any(not O.strip(q, z - shift) for q, _ in sides)]; hid = [z for z in w if z not in seen]
        hit += len(pairs(d, seen, .2)); ok = {i for i, _ in pairs(d, seen, .3)}; out = {i for i, p in enumerate(d) if i not in ok and any(abs(p - z) <= .3 for z in hid)}
        wrong += len(d) - len(ok) - len(out); judged += len(d) - len(out)
    return hit, sum(map(len, T)), wrong, judged
def middle(sides, shift=0.):
    """only the peek removed: joined first, then a line is right within 0.3 m of ANY wall and a wall is shown by any line within 0.2 m (two floors may share one line)"""
    q0 = sides[0][0]; T = O.R.places(dict(q0, W=O.walls(q0, O.G)), shift); D = joined(sides); hit = wrong = judged = 0
    for k, w in enumerate(T):
        d = D.get(k, []); seen = [z for z in w if any(not O.strip(q, z - shift) for q, _ in sides)]
        hit += sum(any(abs(p - z) <= .2 for p in d) for z in seen); st = [2 if any(abs(p - z) <= .3 for z in seen) else 1 if any(abs(p - z) <= .3 for z in w) else 0 for p in d]; wrong += st.count(0); judged += len(st) - st.count(1)
    return hit, sum(map(len, T)), wrong, judged
if __name__ == "__main__":
    for name, rd in (("rule C", O.lines), ("Raven's reader", RR["read"])):
        tot = np.zeros((3, 6)); np_ = [0, 0, 0]
        for h in ("G501", "G502", "G503", "G504"):
            with contextlib.redirect_stdout(io.StringIO()): S = [(q, rd(q)) for q in (O.load(h, s) for s in ("front", "back"))]
            line = f"{name} {h}:"
            for n, f in enumerate((O.union, middle, honest)):
                a, m = f(S), f(S, shift=1.); r = a[0] / a[1], a[2] / max(a[3], 1), m[0] / max(m[1], 1); tot[n] += [*a, m[0], m[1]]; np_[n] += r[0] >= .3 and r[1] <= .3 and r[2] < .05
                line += f"  {('old', 'no peek', 'no peek, one line one wall')[n]} {r[0]:.2f}/{r[1]:.2f}/{r[2]:.2f}"
            print(line, flush=True)
        print(name, "all four:", "  ".join(f"{('old', 'no peek', 'no peek, one line one wall')[n]} {t[0] / t[1]:.3f}/{t[2] / t[3]:.3f}/{t[4] / t[5]:.3f}, {np_[n]} of 4" for n, t in enumerate(tot)), flush=True)
