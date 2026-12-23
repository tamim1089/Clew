"""Fox: three test rows answered from the aimed G502 scans from 20 m. SIMULATED. Frozen rule and limit of crane_far_v4.py; truth only scores."""
import sys, contextlib, io; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F, villa as VL
R = F.R
ALL = {"short": [0, 0], "long": [0, 0]}; MOV = {"short": [0, 0], "long": [0, 0]}
for s in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); M = R.lines(q, "C")
    got = {}
    for k, z in M: got.setdefault(k, []).append(z)
    u = q["u"]; step = u[1] - u[0]
    for shift, T in ((0.0, ALL), (2.5, MOV)):
        errs, found, total, rows = [], 0, 0, []
        for w in [w for w in q["W"] if w["z"][0] < 3]:
            edges = [w["a"]] + [e for d in sorted(w["doors"]) for e in (d[0], d[1])] + [w["b"]]
            for a, b in zip(edges[::2], edges[1::2]):
                if b - a < .15: continue
                lanes = np.flatnonzero((u > a) & (u < b))
                if not len(lanes): continue
                at = w["at"] + shift
                hit = np.array([any(abs(z - at) <= .2 for z in got.get(k, [])) for k in range(len(u))])
                c = "short" if b - a < 1.5 else "long"; T[c][0] += int(hit[lanes].sum()); T[c][1] += len(lanes); total += 1
                on = lanes[hit[lanes]]
                if len(on) < 3: rows.append((w["name"], round(float(b - a), 2), round(float(hit[lanes].mean()), 2), None)); continue
                runs = np.split(on, np.flatnonzero(np.diff(on) > 2) + 1); best = max(runs, key=len)
                i, j = best[0], best[-1]
                while i > 0 and hit[i - 1]: i -= 1
                while j < len(u) - 1 and hit[j + 1]: j += 1
                e = (abs(u[i] - step / 2 - a), abs(u[j] + step / 2 - b)); errs += e; found += 1
                rows.append((w["name"], round(float(b - a), 2), round(float(hit[lanes].mean()), 2), [round(float(x), 1) for x in e]))
        print(f"P1.5.4 {s} {'walls moved 2.5 m' if shift else 'true walls'}: pieces with a run {found} of {total}; end errors median {np.median(errs) if errs else float('nan'):.2f} m, within 0.5 m {np.mean(np.array(errs) <= .5) if errs else 0:.2f} of {len(errs)} ends")
        if not shift:
            for r in rows: print("   piece", r[0], "length", r[1], "shown", r[2], "end errors", r[3])
for name, T in (("true walls", ALL), ("walls moved 2.5 m", MOV)):
    print(f"P1.2.7 {name}: " + ", ".join(f"{c} pieces shown {h / n if n else 0:.2f} of {n * .1:.1f} m" for c, (h, n) in T.items()))
# P1.8.12: straight lines from antenna places through the east door (x 15) and the inner doorway 1.63 m behind it (x 13.37)
for s in ("west", "front"):
    q = np.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz"); tx = q["tx"].astype(float); P = np.unique(np.round(tx[:, :2], 2), axis=0); n = 0; angs = []
    for x0, y0 in P:
        for y1 in np.linspace(4.31, 5.72, 142):
            y2 = y1 + (y1 - y0) / (13.37 - x0) * (15 - 13.37)
            if 6.34 <= y2 <= 7.25: n += 1; angs.append(np.degrees(np.arctan2(y1 - y0, 13.37 - x0))); break
    print(f"P1.8.12 {s}: antenna places {len(P)} (x {P[:,0].min()} to {P[:,0].max()}, y {P[:,1].min()} to {P[:,1].max()}) with a straight line through both east openings: {n}" + (f", at {min(angs):.0f} to {max(angs):.0f} degrees off square" if n else ""))
x0 = 13.37 - (4.31 + 21.82) / ((7.25 - 4.31) / 1.63)  # the nearest front antenna place whose line passes both
print(f"P1.8.12 front: a walk reaching x {x0:.1f} m would have such a line (the aimed walk starts at -0.5)")
