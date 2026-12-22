"""Scans from 20 m (raw_hollow_<house>_<side>_far20_<tag>.npz) to the view JSON that app/live.html is built from. Simulated.
One command, any house the villa model knows:
    python3 sim/lab/heron_far_json.py results/neon/raw_hollow_G502_*_far20_*.npz --page app/live.html
Writes docs/debate/agents/heron/far/view_<house>_far20.json (and the page, with --page). Each step runs through slot.sh
(one core, 90 s) and is kept, so a second run only does what is new.

Walls: Claude's frozen rule (rule A) on Crane's far maps (crane_far_score.one), opposite sides joined by Lynx's rule.
Furniture: Fox's frozen fox_far.side_boxes, west and east files only (that is what it was written for).
Doors: Mole's frozen mole_far.py, the runs of cells it calls doorway.
People: only from a 20 m people file, {docs/debate/agents/wolf or crow, results/neon}/people_marks_<house>_far20.json.
The true plan is never read into the JSON; only the house's size and garden depths are."""
import sys, os, re, json, glob, time, argparse, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = "/tmp/claude-1000/s/314614984985/scratchpad"                    # crane_far_score and mole_far keep files here
OUT = "docs/debate/agents/heron/far"
NAME = re.compile(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz$")
FLOOR_OF = {"pole": "ground", "low": "ground", "drone": "upstairs"}   # a flat wall mirrors back only at the antenna's height


def house_of(villa):
    """width, depth and garden depths of a house: size only."""
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
    import villa as V
    return 15.0, round(float(V.OUT["depth"]), 2), {k: round(float(v), 2) for k, v in V.GAPS.items()}


# ---------------------------------------------------------------- steps, each its own process under slot.sh
def step_walls(path, to):
    villa, side, _ = NAME.search(path).groups(); os.environ.update(HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
    import numpy as np, crane_far_score as F
    u, dv, deep, flip, A0, _, z0, g = F.one(path, villa, side)
    np.savez_compressed(to, u=u, v=dv, A=A0, flip=flip, late=z0)


def step_boxes(path, to):
    """fox_far.py run up to its own scoring part, for one side."""
    villa, side, tag = NAME.search(path).groups(); os.environ.update(HARD="1", VILLA=villa); sys.path[:0] = ["sim", "sim/lab"]
    code = open("sim/lab/fox_far.py").read().split("\ndef hits(")[0]
    sys.argv = ["fox_far.py", villa, "far20_" + tag]
    ns = {"__file__": os.path.abspath("sim/lab/fox_far.py"), "__name__": "fox_far"}; exec(compile(code, "fox_far", "exec"), ns)
    json.dump(ns["side_boxes"](side), open(to, "w"))


def step_doors(path, to):
    villa, side, _ = NAME.search(path).groups()
    calls = f"{SCR}/molefar/{villa}_{side}_calls.json"
    for f in glob.glob(f"{SCR}/molefar/{villa}_{side}_far20_*.npz"):   # his image cache does not look at dates
        os.remove(f)
    subprocess.run([sys.executable, "sim/lab/mole_far.py", "run", villa, side], env=dict(os.environ, HARD="1"), check=True)
    open(to, "w").write(open(calls).read())


def step_merge(villa, work, out, note, files):
    W, D, gaps = house_of(villa)
    import numpy as np, claude_wall_rule as R, crane_controls as C, lynx_merge as J
    floors = {n: dict(walls=[], boxes=[], doors=[], people=[], axes=set()) for n in ("ground", "upstairs")}
    groups = {}
    for f in files:
        _, side, tag = NAME.search(f).groups()
        groups.setdefault((FLOOR_OF.get(tag, "floor not known"), tag, side in ("front", "back")), {})[side] = f
    lines = {}
    for (floor, tag, across), sides in sorted(groups.items()):        # across: walls that run left to right, seen from front and back
        near, far = ("front", "back") if across else ("west", "east")
        q = {s: np.load(f"{work}/walls_{os.path.basename(f)}") for s, f in sides.items()}
        one = next(iter(q.values())); none = np.full(one["A"].shape, -999.)
        A, B = (q[near]["A"] if near in q else none), (q[far]["A"] if far in q else none)
        _, M = R.draw(one["u"], one["v"], A, B)
        i, j = np.nonzero(C.on_at(np.maximum(A, B), R.draw(one["u"], one["v"], A, B)[0]))
        u = one["u"]
        for n, side in enumerate((near, far)):
            runs = []
            for k, p in sorted((int(k), float(p)) for (k, p), a, b in zip(M, i, j) if int(A[a, b] < B[a, b]) == n):
                for r in runs:
                    if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1:
                        r.append((k, p)); break
                else:
                    runs.append([(k, p)])
            lines.setdefault((floor, across), []).extend(
                (side, round(float(np.median([p for _, p in r])), 2), round(float(u[r[0][0]] - .05), 2), round(float(u[r[-1][0]] + .05), 2)) for r in runs)
    for (floor, across), got in lines.items():
        dst = floors["upstairs" if floor == "upstairs" else "ground"]
        dst["axes"].add(across)
        for _, at, a, b in J.join(got):
            ends = ([a, at], [b, at]) if across else ([at, a], [at, b])
            dst["walls"].append({"from": ends[0], "to": ends[1], "sure": "maybe", "floor": floor})
    for (floor, tag, across) in groups:                                # a group that drew nothing was still looked at
        floors["upstairs" if floor == "upstairs" else "ground"]["axes"].add(across)

    ran = dict(furniture=False, doors=False, people=False)
    ground = floors["ground"]
    for f in files:
        _, side, tag = NAME.search(f).groups()
        if tag == "drone":
            continue
        b = f"{work}/boxes_{os.path.basename(f)}.json"
        if os.path.exists(b):
            ran["furniture"] = True
            for q in json.load(open(b)):
                x = q["d"] if side == "west" else W - q["d"] - .5
                ground["boxes"].append(dict(x=round(x, 2), y=round(q["a"], 2), w=.5, d=round(max(q["b"] - q["a"], .25), 2), sure="maybe"))
        c = f"{work}/doors_{os.path.basename(f)}.json"
        if os.path.exists(c):
            ran["doors"] = True
            runs = []
            for depth, along, call in json.load(open(c)):
                if call != "door":
                    continue
                if runs and runs[-1][0] == depth and along - runs[-1][2] <= .31:
                    runs[-1][2] = along
                else:
                    runs.append([depth, along, along])
            for depth, a, b in runs:
                at = depth if side in ("west", "front") else (W - depth if side == "east" else D - depth)
                ends = ([a - .15, at], [b + .15, at]) if side in ("front", "back") else ([at, a - .15], [at, b + .15])
                ground["doors"].append({"from": [round(v, 2) for v in ends[0]], "to": [round(v, 2) for v in ends[1]], "sure": "maybe"})
    people_file = next((p for d in ("docs/debate/agents/wolf", "docs/debate/agents/crow", "results/neon")
                        for p in [f"{d}/people_marks_{villa}_far20.json"] if os.path.exists(p)), None)
    if people_file:
        for name, fl in json.load(open(people_file))["floors"].items():
            if name in floors and fl.get("searched", True):
                floors[name]["people"] = [{k: m[k] for k in ("at", "sure", "r") if k in m} for m in fl.get("people", [])]
                floors[name]["people_searched"] = True
                ran["people"] = True

    # a rule that fires everywhere tells nothing: a pretend house holds about 18 pieces, so more than 40 marks from one side are not drawn
    noisy = 0
    counts = [len(json.load(open(p))) for f in files for p in [f"{work}/boxes_{os.path.basename(f)}.json"] if os.path.exists(p)]
    if counts and max(counts) > 40:
        noisy, ground["boxes"], ran["furniture"] = sum(counts), [], False
        note += f" Furniture: not found at 20 m (the rule fired {noisy} times, so nothing is drawn)."
    # no door outside the house (size only)
    inside = [q for q in ground["doors"] if all(0 <= x <= W and 0 <= y <= D for x, y in (q["from"], q["to"]))]
    outside, ground["doors"] = len(ground["doors"]) - len(inside), inside
    out_floors, not_found = {}, []
    for name, f in floors.items():
        on = bool(f["axes"]) or f.get("people_searched", False)
        if not on:
            out_floors[name] = dict(searched=False); continue
        axes = f["axes"]
        sx, sy = (.5 if True in axes else .6), (.5 if False in axes else .6)        # no rule reads the outer strip
        out_floors[name] = dict(searched=True, walls_searched=bool(axes), walls=f["walls"], boxes=f["boxes"], doors=f["doors"], people=f["people"],
                                boxes_searched=name == "ground" and ran["furniture"], doors_searched=name == "ground" and ran["doors"],
                                people_searched=f.get("people_searched", False),
                                not_searched=[dict(x=0, y=0, w=W, d=sy), dict(x=0, y=round(D - sy, 2), w=W, d=sy),
                                              dict(x=0, y=0, w=sx, d=D), dict(x=W - sx, y=0, w=sx, d=D)])
    g = out_floors["ground"]
    if g.get("searched"):
        not_found = [k for k, flag, item in (("walls", "walls_searched", "walls"), ("furniture", "boxes_searched", "boxes"),
                                             ("doors", "doors_searched", "doors"), ("people", "people_searched", "people")) if g[flag] and not g[item]]
    sides = sorted({NAME.search(f).group(2) for f in files})
    tag = "PRACTICE house" if villa in ("G502", "G503", "G504") else "no setting was tuned on this house"
    one_way = [] if len({s in ("front", "back") for s in sides}) == 2 else ["walls in one direction only"]
    view = dict(status="simulated", dist=20, scanned_at=time.strftime("%H:%M", time.localtime(max(os.path.getmtime(f) for f in files))) + f" ({villa}: {tag})",
                house=dict(width=W, depth=D), gaps=gaps, floors=out_floors, garden=dict(searched=False, items=[]),
                sides=sides, not_looked=one_way, not_found={k: "not found at 20 m" for k in not_found + (["furniture"] if noisy else [])},
                dropped=dict(furniture_marks=noisy, doors_outside_house=outside), note=note)
    json.dump(view, open(out, "w"), indent=1)
    for name, f in out_floors.items():
        print(name, {k: len(f[k]) for k in ("walls", "boxes", "doors", "people")} | {k: f[k] for k in ("walls_searched", "boxes_searched", "doors_searched", "people_searched")} if f["searched"] else "not searched")
    print("not drawn: furniture marks", noisy, "| doors outside the house", outside)
    print("not found at 20 m:", not_found or "-", "| people file:", people_file or "none, so people are 'not looked for'", "->", out)


# ---------------------------------------------------------------- the one command
def slot(*args, log):
    r = subprocess.run(["/home/hex/ai-bridge/slot.sh", sys.executable, os.path.abspath(__file__), *args], capture_output=True, text=True)
    log.write(f"$ {' '.join(args)} -> {r.returncode}\n{r.stdout}{r.stderr[-2000:]}\n")
    if r.returncode:
        print(f"STEP FAILED ({'over 90 s' if r.returncode == 124 else r.returncode}): {' '.join(args)}; that kind stays 'not looked for'", flush=True)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+"); ap.add_argument("--page", help="also build app/live.html's copy here")
    ap.add_argument("--note", default="From 20 m no wall or door rule has passed its test yet, so a line or a door may be false.")
    a = ap.parse_args()
    os.chdir(ROOT)
    houses = {}
    for f in a.files:
        m = NAME.search(f)
        if m and os.path.exists(f):
            houses.setdefault(m.group(1), []).append(f)
        else:
            print("skipped, not a far20 scan:", f)
    assert houses, "no far20 files given"
    assert not any(re.fullmatch(r"G4(0\d|[1-3]\d|40)", h) for h in houses), "G401 to G440 are the final exam and are not opened here"
    assert a.page is None or len(houses) == 1, "--page takes one house at a time"
    for villa, files in houses.items():
        work = f"{SCR}/farjson/{villa}"; os.makedirs(work, exist_ok=True); os.makedirs(OUT, exist_ok=True)
        with open(f"{work}/log.txt", "w") as log:
            for f in sorted(files):
                _, side, tag = NAME.search(f).groups()
                steps = [("walls", f"{work}/walls_{os.path.basename(f)}")]
                if tag == "pole":
                    steps.append(("doors", f"{work}/doors_{os.path.basename(f)}.json"))
                if tag != "drone":
                    if side in ("west", "east"):
                        steps.append(("boxes", f"{work}/boxes_{os.path.basename(f)}.json"))
                for kind, to in steps:
                    if os.path.exists(to) and os.path.getmtime(to) > os.path.getmtime(f):
                        continue
                    if os.path.exists(to):
                        os.remove(to)
                    print(f"{villa} {side} {tag}: {kind} ...", flush=True)
                    r = slot("--step", kind, f, to, log=log)
                    if r.returncode and kind == "walls":
                        files = [x for x in files if x != f]
                        break
            out = f"{OUT}/view_{villa}_far20.json"
            r = slot("--step", "merge", villa, work, out, a.note, *files, log=log)
            print(r.stdout.strip() or r.stderr[-1500:])
            assert not r.returncode, f"merge failed, see {work}/log.txt"
        if a.page:
            subprocess.run([sys.executable, "sim/lab/heron_live_build.py", villa, out, "--page", a.page], check=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--step"]:
        kind, rest = sys.argv[2], sys.argv[3:]
        if kind == "merge":
            step_merge(rest[0], rest[1], rest[2], rest[3], rest[4:])
        else:
            dict(walls=step_walls, boxes=step_boxes, doors=step_doors)[kind](*rest)
    else:
        main()
