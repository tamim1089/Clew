"""The results of lines4_echo.py split by depth behind the nearer outer wall, under 4 m and from 4 m on (ray error is 10 to 11 dB under the echo from 4 m on). Changes nothing in the rule. Simulated.
Usage: python lines4_echo_deep.py places <features folder> <villa> ...   |   score <features folder> <score json>"""
import sys, json, numpy as np, lines4_echo as E
PARTS = (("under 4 m", 0, 4), ("4 m and deeper", 4, 99))
if sys.argv[1] == "places":
    o, names = sys.argv[2], sys.argv[3:]; D = {v: E.load(o, v) for v in names}; seen = np.all([[np.isfinite(D[v][1][a][0]).any((0, 1)) for a in "xy"] for v in names], (0, 1)) if 0 else np.all([np.isfinite(D[v][1]["x"][0]).any((0, 1)) & np.isfinite(D[v][1]["y"][0]).any((0, 1)) for v in names], 0)
    for v in names:
        for a in "xy": D[v][1][a][0][..., ~seen] = np.nan
    P = E.left_out(D, names, False)[0]; print(f"\nBY DEPTH, learned on the other villas, {o}, {'with' if E.WITH else 'without'} band features")
    for v in names:
        for t, lo, hi in PARTS:
            q = {a: (z[0], np.where((z[3] >= lo) & (z[3] < hi), z[1], -1), *z[2:]) for a, z in D[v][1].items()}; print(f"  {v} {t:15s}", " | ".join(f"{k} {x[0]:.2f}, against copy depths {x[1]:.2f} ({x[2]} places)" for k, x in E.beats(P[v], q).items()))
else:
    import lines4 as Q
    J = json.load(open(sys.argv[3]))
    for n, R in J.items():
        for t, lo, hi in PARTS:
            s = np.zeros(4)
            for v, r in R.items():
                H = E.load(sys.argv[2], v)[0]; dp = dict(x=H["DEPTH"], y=H["W"]); cut = lambda L: {a: [w for w in L[a] if lo <= min(w[0], dp[a] - w[0]) < hi] for a in "xy"}; s[:2] += np.array(Q.Y.score(r[-1], cut(H["T"])), float)[:2]; s[2:] += np.array(Q.Y.score(cut(r[-1]), H["T"]), float)[2:]
            print(f"  {n:12s} {t:15s} shown {s[0]:.1f} of {s[1]:.1f} m ({s[0] / max(s[1], 1e-9):.3f}), wrong {s[3]:.1f} of {s[2]:.1f} m ({s[3] / max(s[2], 1e-9):.3f})")
