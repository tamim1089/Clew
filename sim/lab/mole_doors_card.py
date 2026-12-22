"""Mole: DOORS sheet (test_groups.md, DOORS). G502, six doorways on the three walls 1.6, 3.7 and 6.2 m behind the east face, each in a different state in three runs.
Simulated. Prediction in docs/debate/agents/mole/card_sheets.md, written before any run.
  card:   AIM=0.9 EVEN=1 UNION=2 python3 -u sim/lab/mole_doors_card.py          -> /content/neon_out/mole_doors.txt
  laptop: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_doors_card.py --check=<folder>    (builds scenes, traces nothing)
All runs use one row, 1.2 m, through the garden wall: the pole rows read the lintel; 1.2 m has the largest calculated open to shut difference (15 against 3 dB);
the drone rows see only upstairs and do not fit the 25 minutes.
Scored by the frozen rule mole_far_door.py (sha checked) with TRUE wall lines given: only the door call is tested, not the finding of walls."""
import os, sys, io, hashlib, contextlib
import numpy as np
import mole_card_lib as L

# doorway: wall, start, end (m along the house)
DOORS = dict(A=("g_y_street0", 0.50, 1.40), B=("g_y_street0", 3.00, 3.90), C=("g_y_street0", 4.31, 5.722), D=("g_y_street0", 6.40, 7.30),
             E=("g_y_back0", 8.60, 9.50), F=("g_y_step", 6.10, 7.00))
RUNS = dict(doors_r1=dict(A="wood", B="open", C="shut2", D="steel", E="leaf90", F="half"),
            doors_r2=dict(A="open", B="glass", C="half2", D="wood", E="steel", F="wood"),
            doors_r3=dict(A="gap", B="wood", C="open", D="leaf90", E="open", F="open"))
OPEN, SHUT = ("open", "leaf90", "half", "half2"), ("wood", "steel", "glass", "shut2")     # "gap" (10 cm ajar) is neither and is shown apart


def change(states):
    def f(V):
        walls = {w["name"]: w for w in V.WALLS}
        for n in ("g_y_street0", "g_y_back0", "g_y_step"): walls[n]["doors"] = [(a, b) for w, a, b in DOORS.values() if w == n]
        V.FURNITURE[:] = [q for q in V.FURNITURE if not q["name"].startswith("door_g_y")]
        for k, st in states.items():
            w, a, b = DOORS[k]; x = walls[w]["at"]; mid = (a + b) / 2
            leaf = lambda s0, s1, mat, n="", dx=0.0: V.FURNITURE.append(L.box(f"door_{k}{n}", mat, (x - 0.02 + dx, x + 0.02 + dx, s0, s1, 0.01, 2.09), "door"))
            if st == "wood": leaf(a + .02, b - .02, "door_wood")
            elif st == "steel": leaf(a + .02, b - .02, "itu_metal")
            elif st == "glass": leaf(a + .02, b - .02, "itu_glass")
            elif st == "shut2": leaf(a + .02, mid - .005, "door_wood", "1"); leaf(mid + .005, b - .02, "door_wood", "2")
            elif st == "half2": leaf(a + .02, mid - .005, "door_wood", "1")                               # one leaf of a double door open
            elif st == "half": leaf(a + .02, mid, "door_wood", "", 0.05)                                  # sliding panel half across
            elif st == "gap": leaf(a + .02, b - .12, "door_wood")
            elif st == "leaf90":                                                                           # swung away from the radar, on the hinge side
                V.FURNITURE.append(L.box(f"door_{k}", "door_wood", (x - (b - a), x - 0.06, a + .02, a + .06, 0.01, 2.09), "door"))
    return f


TODO = [(t, (1.2,), change(s)) for t, s in RUNS.items()]


def frozen_calls(path):
    """mole_far_door.py up to its truth part, unchanged; its wall finder is replaced by the true lines of the two walls"""
    src = open(os.path.join(L.HERE, "mole_far_door.py"), "rb").read()
    assert hashlib.sha256(src).hexdigest()[:16] == L.SHA_RULE, "the frozen rule changed"
    head = src.decode().split("import villa as V\nW = CC.S.walls_of")[0]
    name = os.path.basename(path).split("far20_")[1][:-4]
    import crane_far_c as CC
    load, lines = CC.load, CC.lines
    def given(q, rule, *a, **k):
        import villa as V
        u = q["u"]; return [(i, 15.0 - w["at"]) for w in V.WALLS if w["name"] in ("g_y_street0", "g_y_back0", "g_y_step") for i, x in enumerate(u) if w["a"] < x < w["b"]]
    CC.load = lambda f: load(path); CC.lines = given
    argv, sys.argv = sys.argv, ["mole_far_door.py", L.VILLA, "west", name]; g = dict(__name__="rule", __file__=os.path.join(L.HERE, "mole_far_door.py"))
    try:
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(head, "mole_far_door", "exec"), g)
    finally:
        sys.argv = argv; CC.load, CC.lines = load, lines
    return g["calls"], load(path)


def score(files):
    os.environ.update(VILLA=L.VILLA, HARD="1", SIDE="west")
    import importlib, villa as V; importlib.reload(V)
    out = [f"DOORS sheet, simulated, G502 east, row 1.2 m, true wall lines given. AIM={os.environ.get('AIM')} EVEN={os.environ.get('EVEN')} UNION={os.environ.get('UNION')}",
           "run door state   | lanes open/wall/unknown | call    | level at the door, dB against the face"]
    res = []
    for tag, path in files.items():
        calls, q = frozen_calls(L.as_west(path, tag)); u = q["u"]
        for k, st in RUNS[tag].items():
            w, a, b = DOORS[k]; d = 15.0 - next(x["at"] for x in V.WALLS if x["name"] == w)
            c = [v for dd, i, v in calls if abs(dd - d) < .2 and a + .05 < u[i] < b - .05]
            no, nw = c.count("open"), c.count("wall")
            call = "open" if no >= 6 else "shut" if c and nw >= len(c) / 2 else "unknown"
            at = np.abs(q["v"] - (d + .15)) <= .15; lev = float(np.median(q["Az"][(u > a + .1) & (u < b - .1)][:, at].max(1)))
            res.append((tag, k, st, call, lev)); out.append(f"{tag[-2:]}  {k}   {st:7s}| {no:3d} {nw:3d} {len(c) - no - nw:3d} | {call:7s} | {lev:6.1f}")
    o = [r for r in res if r[2] in OPEN]; s = [r for r in res if r[2] in SHUT]
    if o and s:
        ro = sum(r[3] == "open" for r in o) / len(o); rs = sum(r[3] == "shut" for r in s) / len(s)
        out.append(f"open told right {sum(r[3] == 'open' for r in o)}/{len(o)}, shut told right {sum(r[3] == 'shut' for r in s)}/{len(s)}; with 73 % of doors shut: {.73 * rs + .27 * ro:.2f} (always saying shut: 0.73)")
    n = hit = 0
    for k in DOORS:
        a_, b_ = [r[4] for r in o if r[1] == k], [r[4] for r in s if r[1] == k]
        if a_ and b_:
            diff = float(np.mean(b_) - np.mean(a_)); n += 1; hit += diff >= 3; out.append(f"door {k}: shut minus open level {diff:+.1f} dB")
    out.append(f"doorways where open reads 3 dB or more under shut: {hit}/{n}")
    print("\n".join(out)); open(f"{L.OUT}/mole_doors.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    a = dict(q.lstrip("-").split("=", 1) if "=" in q else (q.lstrip("-"), "1") for q in sys.argv[1:])
    if "check" in a: L.check(TODO, a["check"])
    elif "score-file" in a: score({"doors_r1": a["score-file"]})                  # code check on any stored scan
    else:
        assert os.environ.get("AIM") and os.environ.get("UNION") == "2" and os.environ.get("EVEN") == "1", "set AIM=0.9 EVEN=1 UNION=2"
        os.chdir(L.ROOT); score(L.jobs(TODO, 25))
