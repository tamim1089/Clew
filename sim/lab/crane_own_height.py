"""MARK U and MARK W of docs/debate/NIGHT.md (12:40). Frozen before G501 arrives. Simulated, seen houses. Truth only scores.
Upper floor: the 4.1 m row ALONE (from the _z41_59 file, else the _z41_41 file), rule C with the limit at -32 dB, nothing else changed.
Ground floor: the stored _over scans as the exam reads them (crane_over's way: rule C, limit by the face's colour). Both men on one plan by crane_over.union, unchanged.
A line counts against its own floor; beside it the SAME lines judged the old way, against a wall of any floor.
  python sim/lab/crane_own_height.py G503          one house per call (under 90 s); results kept in docs/debate/agents/crane/own_height.json, both marks tallied from it"""
import os, sys, io, contextlib, warnings, tempfile, atexit, shutil, json; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F, crane_over as O
V, R = F.V, F.R; TMP = tempfile.mkdtemp(prefix="own_", dir=V.T.TMP); atexit.register(shutil.rmtree, TMP, True)
KEEP = "docs/debate/agents/crane/own_height.json"; HOUSES = ("G501", "G502", "G503", "G504"); UP_LIMIT = -32.
_focus = V.S.ns["focus_side_fullband"]      # rule C reads only the "late_" map; the other one (rule A's) is left empty: half the time, same lines
V.S.ns["focus_side_fullband"] = lambda f, *k: _focus(f, *k) if os.path.basename(f).startswith("late_") else (None, np.array([0., 20.]), np.array([-5., 40.]), np.zeros((2, 2)), 0)
path = lambda h, s, tag: f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_{tag}.npz"

def load(f):
    with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); q["heard"], _, _, q["law"] = V.heard(f)
    return q

def row41(h, s):
    """(file with the 4.1 m pairs only, each pair once; which file it came from) or (None, None)"""
    for tag in ("z41_59", "z41_41"):
        if not os.path.exists(path(h, s, tag)): continue
        d = dict(np.load(path(h, s, tag))); k = np.flatnonzero((np.abs(d["tx"][:, 2] - 4.1) < .02) & (np.abs(d["rx"][:, 2] - 4.1) < .02))
        k = k[np.sort(np.unique(np.round(np.c_[d["tx"][k], d["rx"][k]], 3), axis=0, return_index=True)[1])]
        p = f"{TMP}/raw_hollow_{h}_{s}_far20_row410.npz"; np.savez(p, **{n: (x[k] if n in ("tx", "rx", "H_hollow") else x) for n, x in d.items()}); return p, tag
    return None, None

def count(sides, floor, own):
    """[shown, places, wrong, judged, shown with walls moved 1 m, places moved] for one floor's lines; own: judged against that floor's walls, else any floor's"""
    S = [(dict(q, W=O.walls(q, (floor,))) if own else q, M) for q, M in sides]
    a, m = O.union(S, (floor,)), O.union(S, (floor,), 1.); return [*map(int, a), int(m[0]), int(m[1])]

def show(label, c):
    sh, wr, mv = c[0] / max(c[1], 1), c[2] / max(c[3], 1), c[4] / max(c[5], 1)
    print(f"   {label:44s} shown {sh:.2f} of {c[1] * .1:.1f} m, wrong {wr:.2f} of {c[3] * .1:.1f} m, moved {mv:.2f}  {'met' if sh >= .3 and wr <= .3 and mv < .05 else 'not met'}")
    return sh >= .3 and wr <= .3 and mv < .05

if __name__ == "__main__":
    h = sys.argv[1]; up, ground, missing = [], [], []; print(f"== {h}")
    for s in ("front", "back"):
        p, tag = row41(h, s)
        if p:
            q = load(p); q["lim"] = UP_LIMIT; up.append((q, O.lines(q))); print(f"   upper, {s}: 4.1 m row of _{tag}, limit {UP_LIMIT:.0f} dB, face {q['law']:+.1f} dB{'' if q['heard'] else ' NOT HEARD'}")
        else: missing.append(f"{s} 4.1 m")
        if os.path.exists(path(h, s, "over")):
            q = load(path(h, s, "over")); ground.append((q, O.lines(q))); print(f"   ground, {s}: _over, type {q['type']}, limit {q['lim']:.1f} dB, face {q['law']:+.1f} dB{'' if q['heard'] else ' NOT HEARD'}")
        else: missing.append(f"{s} over")
    print(f"   MISSING: {', '.join(missing) or 'nothing'}")
    K = json.load(open(KEEP)) if os.path.exists(KEEP) else {}; K[h] = {}
    if up:
        two = len(up) == 2; tagn = "two men" if two else "one man, a look"
        for own in (True, False):
            c = count(up, "up", own); ok = show(f"U upper floor, {tagn}, {'own floor' if own else 'any floor (same lines)'}", c)
            if own and two: K[h]["U"] = ok
    if up and ground:
        two = len(up) == 2 and len(ground) == 2; tagn = "two men" if two else "one side or more missing, a look"
        for own in (True, False):
            c = [a + b for a, b in zip(count(ground, "ground", own), count(up, "up", own))]; ok = show(f"W whole house, {tagn}, {'own floor' if own else 'any floor (same lines)'}", c)
            if own and two: K[h]["W"] = ok
        show("ground lines alone, own floor", count(ground, "ground", True))
    if ground:      # the exam as it is run today, for the same house
        a, m = O.union(ground), O.union(ground, shift=1.); show(f"exam today (_over, both floors, {len(ground)} side(s))", [*map(int, a), int(m[0]), int(m[1])])
    json.dump(K, open(KEEP, "w"), indent=0)
    for n in "UW":
        d = {x: K[x][n] for x in HOUSES if n in K.get(x, {})}; good = sum(d.values())
        print(f"MARK {n}: {good} of {len(d)} houses met, {len(HOUSES) - len(d)} not yet complete -> " + ("MET" if good >= 3 else "NOT MET" if len(d) - good >= 2 else "open"))
