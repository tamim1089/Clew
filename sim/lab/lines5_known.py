"""Known plan test on one villa, all four sides, low and high row. TRUE PLAN USED, not a result. Main case: low row of the side with most inner wall under 4 m, chosen from the plan. Usage: python lines5_known.py <profile> G502 [without x from,to on back]"""
import sys, os; os.environ["VILLA"] = sys.argv[2]; os.environ["HARD"] = "1"
import numpy as np, lines5_family as L, lines4_echo as E
prof, v = sys.argv[1:3]; assert v in ("G501", "G502"); H = E.house(v); job = []
for s in E.SCANS:
    ax = next(a for a, q in E.AX.items() if s in q); D = H["DEPTH"] if ax == "x" else H["W"]; W = [((t if s in ("front", "west") else D - t) - .05, p, e) for t, sp in H["T"][ax] for p, e in sp]; W = [w for w in W if w[0] < 4.]; job.append((sum(e - p for _, p, e in W), s, W))
job.sort(key=lambda q: -q[0]); print("inner wall under 4 m by side, from the plan:", {s: round(m, 1) for m, s, _ in job}, "-> main case", job[0][1], "low row", flush=True)
for m, s, W in job:
    q = np.load(f"{prof}/{v}_{E.SCANS[s][0]}.npz")
    if not W: print(s, "no inner wall under 4 m"); continue
    for row in ("low", "high"):
        lo, hi = E.ROWS[row]; k = (q["z"][:, 0] >= lo - .01) & (q["z"][:, 1] <= hi + .01); S, x = E.wide(q["S"][k], q["x"]); print(f"\n{v} {s} {row} row, walk {float(q['dist']):.2f} m, g {H['GAPS'][s]:.2f}, n {H['NB'].get(s)}; walls {[(round(a, 2), round(b, 1), round(c, 1)) for a, b, c in W]}", flush=True)
        for name, cut in [("whole side", None)] + ([("without house x 5.4 to 6.9 (air-conditioner)", (5.4, 6.9))] if v == "G502" and s == "back" else []):
            u = np.ones(len(x), bool) if cut is None else (x < cut[0]) | (x > cut[1]); T = S.copy(); T[:, ~u] = 0; R = L.Record(T, x, q["d"], q["f"], float(q["dist"]), q["z"][k].astype(float)); print(f" {name}, outer slab eps {R.slab[0]:.2f} loss {R.slab[1]:.0f}"); L.test(R, W, H["GAPS"][s], H["NB"].get(s), say=lambda t: print(t, flush=True))
