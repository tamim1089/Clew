"""Scans from 20 m (raw_hollow_<house>_<side>_far20_<tag>.npz) to the view JSON that app/live.html is built from. Simulated.
One command, any house the villa model knows:
    python3 sim/lab/heron_far_json.py results/neon/raw_hollow_G502_*_far20_*.npz --page app/live.html
Beside the true plan: sim/lab/heron_truth_page.py (takes the same files).
Writes docs/debate/agents/heron/far/view_<house>_far20.json (and the page, with --page). Each step runs through slot.sh
(one core, 90 s) and is kept, so a second run only does what is new.

Walls: Crane's frozen rule C (crane_far_c.py) on his far maps; floor "not known" unless a low or drone file says
(his floor rule is not judged here yet). Pieces on one line less than 1 m apart are one wall; the gap is kept as "gaps".
Furniture: Fox's frozen fox_far_w.side_boxes (his rule with the range repeat wrapped), west and east files only (that is what it was written for).
Doors: none. Mole's frozen far rule died on its own kill line (mole/far_score_west.txt), so it is not run.
People: only from a 20 m people file, {docs/debate/agents/wolf or crow, results/neon}/people_marks_<house>_far20.json.
The true plan is never read into the JSON; only the house's size and garden depths are."""
import sys, os, re, json, glob, time, argparse, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCR = "/tmp/claude-1000/s/314614984985/scratchpad"                    # crane_far_score and mole_far keep files here
OUT = "docs/debate/agents/heron/far"
NAME = re.compile(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz$")


def house_of(villa):
    """width, depth and garden depths of a house: size only."""
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
    import villa as V
    return 15.0, round(float(V.OUT["depth"]), 2), {k: round(float(v), 2) for k, v in V.GAPS.items()}


NEAR = 1.2                                                            # the outer wall's own echo: nothing is read closer behind it


# ---------------------------------------------------------------- steps, each its own process under slot.sh
def step_walls(path, to):
    """Rule C's marks. Built from crane_far_score.one and crane_far_c.lines; their load() is not used because it reads the plan."""
    villa, side, tag = NAME.search(path).groups(); os.environ.update(HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
    his = f"docs/debate/agents/crane/far_marks_{villa}_{side}_{tag}.json"
    if os.path.exists(his) and os.path.getmtime(his) > os.path.getmtime(path):      # Crane's own marks, if newer than the scan
        deep = house_of(villa)[1] if side == "back" else 15.0
        json.dump([[round(deep - m["depth"], 2) if side in ("east", "back") else m["depth"], m["u0"], m["u1"]] for m in json.load(open(his))], open(to, "w"))
        return
    import numpy as np, hashlib, crane_far_score as F, crane_far_c as R
    assert hashlib.sha256(open("sim/lab/crane_far_c.py", "rb").read()).hexdigest()[:16] == "09fa4ab3cf182ec5", "rule C has changed since it was frozen"
    u, v, deep, flip, A0, Az, z0, g = F.one(path, villa, side)
    q = dict(u=u, v=v, deep=deep, flip=flip, A0=A0, Az=Az, g=g, gap=float(np.load(path)["dist"]) - R.STAND)
    runs = []
    for k, p in sorted((int(k), float(p)) for k, p in R.lines(q, "C")):      # p: metres from the west or front face
        r = next((r for r in runs if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1), None)
        if r:
            r.append((k, p))
        else:
            runs.append([(k, p)])
    json.dump([[round(float(np.median([p for _, p in r])), 2), round(float(u[r[0][0]] - .05), 2), round(float(u[r[-1][0]] + .05), 2)] for r in runs], open(to, "w"))


def step_boxes(path, to):
    """fox_far_w.py run up to its own scoring part, for one side."""
    villa, side, tag = NAME.search(path).groups(); os.environ.update(HARD="1", VILLA=villa); sys.path[:0] = ["sim", "sim/lab"]
    code = open("sim/lab/fox_far_w.py").read().split("\ndef hits(")[0]
    sys.argv = ["fox_far.py", villa, "far20_" + tag]
    ns = {"__file__": os.path.abspath("sim/lab/fox_far_w.py"), "__name__": "fox_far_w"}; exec(compile(code, "fox_far_w", "exec"), ns)
    json.dump(ns["side_boxes"](side), open(to, "w"))


def step_merge(villa, work, out, note, files):
    W, D, gaps = house_of(villa)
    import numpy as np
    floors = {n: dict(walls=[], boxes=[], doors=[], people=[], axes=set()) for n in ("ground", "upstairs")}
    marks = []                                        # [across, depth, from, to, tag, side]; across: the wall runs left to right
    for f in files:
        _, side, tag = NAME.search(f).groups()
        across = side in ("front", "back")
        end = D if across else W                      # Crane: nothing nearer than 1.2 m behind the face that was looked at
        marks += [[across, d, a, b, tag, side] for d, a, b in json.load(open(f"{work}/wallsC_{os.path.basename(f)}.json"))
                  if (end - d if side in ("east", "back") else d) >= NEAR]
        floors["ground"]["axes"].add(across)
    def floor_of(m):                                  # Crane: low rows only say ground, drone rows only say upstairs
        seen = {t.split("_")[0] for x, d, a, b, t, sd in marks if sd == m[5] and abs(d - m[1]) <= .2 and min(b, m[3]) - max(a, m[2]) > 0}
        return "ground" if "low" in seen and "drone" not in seen else "upstairs" if "drone" in seen and "low" not in seen else "floor not known"
    joined = []                                       # pieces on one line, less than 1 m apart, are one wall; the gap is kept
    for m in sorted(marks, key=lambda m: (m[0], floor_of(m) == "upstairs", m[1], m[2])):
        fl = floor_of(m)
        for w in joined:
            if w["across"] == m[0] and w["floor"] == fl and abs(w["depth"] - m[1]) <= .2 and m[2] - w["b"] < 1.0 and w["a"] - m[3] < 1.0:
                if m[2] > w["b"]:
                    w["gaps"].append((w["b"], m[2]))
                if m[3] < w["a"]:
                    w["gaps"].append((m[3], w["a"]))
                w["two"] = w["two"] or (m[4] not in w["tags"] and min(w["b"], m[3]) > max(w["a"], m[2]))
                w["a"], w["b"] = min(w["a"], m[2]), max(w["b"], m[3]); w["tags"].add(m[4])
                break
        else:
            joined.append(dict(across=m[0], depth=m[1], a=m[2], b=m[3], floor=fl, tags={m[4]}, two=False, gaps=[]))
    def ends(across, d, a, b):
        return ([a, d], [b, d]) if across else ([d, a], [d, b])
    for w in joined:
        x, y = ends(w["across"], w["depth"], w["a"], w["b"])
        dst = floors["upstairs" if w["floor"] == "upstairs" else "ground"]
        dst["axes"].add(w["across"])
        dst["walls"].append({"from": x, "to": y, "sure": "maybe", "floor": w["floor"], "two": w["two"],
                             "gaps": [list(ends(w["across"], w["depth"], round(a, 2), round(b, 2))) for a, b in w["gaps"]]})

    ran = dict(furniture=False, people=False)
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
    # where each unit walked, from the antenna positions in the scans (lowest rows first)
    walks = {}
    for f in sorted(files, key=lambda f: not NAME.search(f).group(3).startswith("pole")):
        side = NAME.search(f).group(2)
        if side not in walks:
            q = np.load(f); walks[side] = dict(side=side, **{"from": round(float(q["tx"][:, 0].min()), 2), "to": round(float(q["tx"][:, 0].max()), 2), "dist": round(float(q["dist"]), 2)})
    # rule C drops every echo within 0.25 m of one and two garden depths behind the face, so a wall of that direction there is never drawn.
    # Lines are drawn 0.15 m nearer than the echo, so the lost wall positions run from 0.40 m short of a copy to 0.25 m past it.
    lost = {}
    for side, w in walks.items():
        g = w["dist"] - 20.0
        iv = [(0.0, NEAR)] + [(k * g - .40, k * g + .25) for k in (1, 2)]
        if side in ("east", "back"):
            end = W if side == "east" else D
            iv = [(end - b, end - a) for a, b in iv]
        lost.setdefault(side in ("front", "back"), []).append(iv)
    blind = []
    for across, per_side in lost.items():
        both = per_side[0]                      # lost only where every side that looked in this direction lost it
        for other in per_side[1:]:
            both = [(max(a, c), min(b, d)) for a, b in both for c, d in other if min(b, d) > max(a, c)]
        for a, b in both:
            a, b = round(max(a, 0), 2), round(min(b, D if across else W), 2)
            if b > a:
                blind.append(dict(x=0, y=a, w=W, d=round(b - a, 2), across=True) if across else dict(x=a, y=0, w=round(b - a, 2), d=D, across=False))
    out_floors, not_found = {}, []
    for name, f in floors.items():
        on = bool(f["axes"]) or f.get("people_searched", False)
        if not on:
            out_floors[name] = dict(searched=False); continue
        axes = f["axes"]
        sx, sy = (.5 if True in axes else .6), (.5 if False in axes else .6)        # no rule reads the outer strip
        out_floors[name] = dict(searched=True, walls_searched=bool(axes), walls=f["walls"], boxes=f["boxes"], doors=f["doors"], people=f["people"],
                                boxes_searched=name == "ground" and ran["furniture"], doors_searched=False,
                                people_searched=f.get("people_searched", False),
                                not_searched=[dict(x=0, y=0, w=W, d=sy), dict(x=0, y=round(D - sy, 2), w=W, d=sy),
                                              dict(x=0, y=0, w=sx, d=D), dict(x=W - sx, y=0, w=sx, d=D)])
    g = out_floors["ground"]
    if g.get("searched"):
        g["blind"] = blind
    if g.get("searched"):
        not_found = [k for k, flag, item in (("walls", "walls_searched", "walls"), ("furniture", "boxes_searched", "boxes"),
                                             ("doors", "doors_searched", "doors"), ("people", "people_searched", "people")) if g[flag] and not g[item]]
    sides = sorted({NAME.search(f).group(2) for f in files})
    tag = "PRACTICE house" if villa in ("G502", "G503", "G504") else "no setting was tuned on this house"
    one_way = [] if len({s in ("front", "back") for s in sides}) == 2 else ["walls in one direction only"]
    view = dict(status="simulated", dist=20, scanned_at=time.strftime("%H:%M", time.localtime(max(os.path.getmtime(f) for f in files))) + f" ({villa}: {tag})",
                house=dict(width=W, depth=D), gaps=gaps, floors=out_floors, garden=dict(searched=False, items=[]), walks=list(walks.values()),
                sides=sides, not_looked=one_way, redo=any(not f.endswith("_aim.npz") for f in files), not_found={k: "not found at 20 m" for k in not_found + ["doors"] + (["furniture"] if noisy else [])},
                dropped=dict(furniture_marks=noisy), note=note + " Doors: not found at 20 m (the door rule failed its test).")
    json.dump(view, open(out, "w"), indent=1)
    for name, f in out_floors.items():
        print(name, {k: len(f[k]) for k in ("walls", "boxes", "doors", "people")} | {k: f[k] for k in ("walls_searched", "boxes_searched", "doors_searched", "people_searched")} if f["searched"] else "not searched")
    print("not drawn: furniture marks", noisy, "| doors: rule failed its test")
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
    ap.add_argument("--note", default="From 20 m some lines may be false.")
    a = ap.parse_args()
    os.chdir(ROOT)
    houses = {}
    for f in a.files:
        m = NAME.search(f)
        if m and os.path.exists(f) and re.fullmatch(r"(pole|low|drone|high)(_aim)?|pole_fine", m.group(3)):      # test files (pole_even and the like) are not used
            houses.setdefault(m.group(1), []).append(f)
        else:
            print("skipped (not a far20 scan of a known kind):", f)
    assert houses, "no far20 files given"
    for villa, files in houses.items():          # aimed-ray files replace every older file of their side; else 4 MHz (pole_fine) replaces pole
        aimed = {NAME.search(f).group(2) for f in files if f.endswith("_aim.npz")}
        houses[villa] = [f for f in files if (f.endswith("_aim.npz") or NAME.search(f).group(2) not in aimed)
                         and not (f.endswith("_far20_pole.npz") and f.replace("_pole.npz", "_pole_fine.npz") in files)]
    assert not any(re.fullmatch(r"G4(0\d|[1-3]\d|40)", h) for h in houses), "G401 to G440 are the final exam and are not opened here"
    assert a.page is None or len(houses) == 1, "--page takes one house at a time"
    for villa, files in houses.items():
        work = f"{SCR}/farjson/{villa}"; os.makedirs(work, exist_ok=True); os.makedirs(OUT, exist_ok=True)
        with open(f"{work}/log.txt", "w") as log:
            for f in sorted(files):
                _, side, tag = NAME.search(f).groups()
                steps = [("walls", f"{work}/wallsC_{os.path.basename(f)}.json")]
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
            dict(walls=step_walls, boxes=step_boxes)[kind](*rest)
    else:
        main()
