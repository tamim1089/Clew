"""Mole: FEATURES sheet (test_groups.md, FEATURES). G502 with eight building features at separate spots near the east face, and its bare twin, same job and seed.
Simulated. Prediction in docs/debate/agents/mole/card_sheets.md, written before any run.
  card:   AIM=0.9 EVEN=1 UNION=2 python3 -u sim/lab/mole_feat_card.py          -> /content/neon_out/mole_features.txt
  laptop: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_feat_card.py --check=<folder>
Rows: 1.2 m (through the garden wall, sees what stands on the floor) and 2.8 m (over it, sees beam height and is what the wall rule was set on).
Not in: niche and courtyard (need new wall shapes), garage, porch and roof room (not on the east face)."""
import os, sys, io, contextlib
import numpy as np
import mole_card_lib as L

# name: list of (depth from the east face a, b, along a, b, height a, b, material); the first entry is the one looked at
F = dict(column=[(0.6, 0.9, 1.0, 1.3, 0.0, 3.5, "itu_concrete")],
         stair=[(0.6, 1.5, 3.3 + 0.28 * i, 3.58 + 0.28 * i, 0.0, 0.25 * (i + 1), "itu_concrete") for i in range(6)],
         shaft=[(0.7, 1.5, 5.2, 6.0, 0.0, 3.5, "itu_concrete"), (1.0, 1.1, 5.55, 5.65, 0.0, 3.5, "itu_metal")],
         pipes=[(0.8, 0.9, 6.9, 7.0, 0.0, 3.5, "itu_metal"), (0.8, 0.9, 7.2, 7.3, 0.0, 3.5, "itu_metal")],
         gypsum=[(0.9, 1.0, 7.9, 8.9, 0.0, 3.0, "gyp")],
         beam=[(0.8, 1.0, 9.2, 10.4, 2.6, 3.0, "itu_concrete")],
         socket=[(1.55, 1.58, 2.0, 2.1, 0.25, 0.35, "itu_metal")],
         balcony=[(-1.2, 0.0, 10.2, 11.4, 3.3, 3.45, "itu_concrete"), (-1.2, -1.1, 10.2, 11.4, 3.45, 4.45, "itu_concrete")])
WALLS = ("g_y_street0", "g_y_back0", "g_y_step")


def featured(V):
    V.CUSTOM["gyp"] = (2.73, 0.026, 0.0125)                      # plasterboard, ITU-R P.2040 at 3.2 GHz
    for n, parts in F.items():
        for i, (d0, d1, s0, s1, z0, z1, m) in enumerate(parts): V.FURNITURE.append(L.box(f"feat_{n}_{i}", m, (15.0 - d1, 15.0 - d0, s0, s1, z0, z1)))


bare = lambda V: None
TODO = [("feat_bare_low", (1.2,), bare), ("feat_full_low", (1.2,), featured), ("feat_bare_high", (2.8,), bare), ("feat_full_high", (2.8,), featured)]


def score(files):
    os.environ.update(VILLA=L.VILLA, HARD="1", SIDE="west")
    import importlib, villa as V; importlib.reload(V)
    import crane_far_c as CC
    Q = {}
    for t, p in files.items():
        with contextlib.redirect_stdout(io.StringIO()): q = CC.load(L.as_west(p, t)); Q[t] = (q, CC.lines(q, "C"))
    out = [f"FEATURES sheet, simulated, G502 east. AIM={os.environ.get('AIM')} EVEN={os.environ.get('EVEN')} UNION={os.environ.get('UNION')}",
           "row  | feature  | bare dB | with dB | change | over the -32 dB drawing limit"]
    for r in ("low", "high"):
        if f"feat_bare_{r}" not in Q or f"feat_full_{r}" not in Q: out.append(f"{r}: NOT RUN"); continue
        for n, parts in F.items():
            d0, _, s0, s1 = parts[0][:4]; s1 = max(p[3] for p in parts)
            if d0 < 0.6: out.append(f"{r:4s} | {n:8s} | not looked at (outside the face); only its effect on walls counts"); continue
            lv = []
            for k in ("bare", "full"):
                q = Q[f"feat_{k}_{r}"][0]; u, v = q["u"], q["v"]; lv.append(float(q["Az"][(u > s0 - .1) & (u < s1 + .1)][:, np.abs(v - (d0 + .15)) <= .2].max()))
            out.append(f"{r:4s} | {n:8s} | {lv[0]:7.1f} | {lv[1]:7.1f} | {lv[1] - lv[0]:+6.1f} | {'yes' if lv[1] > -32 and lv[1] - lv[0] >= 3 else 'no'}")
        for k in ("bare", "full"):
            q, M = Q[f"feat_{k}_{r}"]; u = q["u"]; n = hit = 0
            for w in V.WALLS:
                if w["name"] not in WALLS: continue
                for i, x in enumerate(u):
                    if not (w["a"] < x < w["b"]) or any(a <= x <= b for a, b in w["doors"]): continue
                    n += 1; hit += any(j == i and abs(p - (15.0 - w["at"])) <= .2 for j, p in M)
            out.append(f"{r:4s} | walls behind, {k}: {hit}/{n} lanes shown = {hit / n:.2f}; {len(M) * .1:.1f} m of line drawn in all")
    print("\n".join(out)); open(f"{L.OUT}/mole_features.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    a = dict(q.lstrip("-").split("=", 1) if "=" in q else (q.lstrip("-"), "1") for q in sys.argv[1:])
    if "check" in a: L.check(TODO, a["check"])
    elif "score-file" in a: score({t: a["score-file"] for t, _, _ in TODO[:2]})
    else:
        assert os.environ.get("AIM") and os.environ.get("UNION") == "2" and os.environ.get("EVEN") == "1", "set AIM=0.9 EVEN=1 UNION=2"
        os.chdir(L.ROOT); score(L.jobs(TODO, 35))
