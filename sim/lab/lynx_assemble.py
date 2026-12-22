"""One command from scan files to the officer's picture (lynx). Calls the others' frozen rules and changes none. Simulated scans.

  lynx_assemble.py G503                      radar steps, then truth panel, then pictures
  lynx_assemble.py G502 --truth-from G503    proof: another house's plan in the truth panel, radar part must not change

Run it WITHOUT slot.sh: it puts every step through slot.sh itself (one step is under 90 s, the whole run is not).
Walls: claude_wall_rule.draw (frozen 21:27), maps from proof_edge_rule.sides (west+east) and claude_wall_rule_fb.maps (front+back).
Low things: Fox (fox_box.py) when the low rows are home. Slots, each a JSON with floors.ground / floors.upstairs, read if present:
  doors_marks_<house>.json (Mole, "doors"), things_marks_<house>.json (Fox, "boxes"), people_marks_<house>.json (Crow, "people"),
  upstairs_marks_<house>.json ("walls"), looked for in docs/debate/agents/<mole|fox|crow>/ and results/neon/.
The radar steps get only what is seen from outside: a stand-in 'villa' module, and every file they open is checked."""
import sys, os, json, time, hashlib, subprocess, types, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT); sys.path[:0] = ["sim", "sim/lab", "sim/figs"]
OUTDIR = "docs/debate/agents/lynx/assemble"
FROZEN = {"sim/lab/claude_wall_rule.py": "93b795336bb97c44", "sim/lab/claude_wall_rule_fb.py": "b66d1a05f6d3d1e5",
          "sim/lab/claude_own_level.py": "54655554530e4a97", "sim/lab/lynx_merge.py": "5257d5c775587417", "sim/lab/proof_edge_rule.py": "3e6058f04537e10d"}
SIDES = ("west", "east", "front", "back")
scan = lambda villa, side, tag="d100_noext_fb40": f"results/neon/raw_hollow_{villa}_{side}_{tag}.npz"


def outside(villa):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V
    keep = [{k: w.get(k, []) for k in ("name", "at", "axis", "a", "b", "windows", "doors")} for w in V.WALLS if w.get("grp") != "in" and w["z"][0] < .1]
    for w in keep: w["grp"] = "out"; w["z"] = [0, 7]
    json.dump(dict(depth=V.OUT["depth"], width=15.0, eps=V.HB_EPS, epsf_out=V.EPSF.get("out", 1.0), t_out=V.EXT_T, walls=keep), open(f"{OUTDIR}/outside_{villa}.json", "w"))


def blind(villa):
    """Set up a radar step: only the outside of the house exists. Returns the outline and a check to call at the end."""
    opened = []
    sys.addaudithook(lambda ev, a: opened.append(str(a[0])) if ev == "open" and isinstance(a[0], str) else None)
    O = json.load(open(f"{OUTDIR}/outside_{villa}.json"))
    fake = types.ModuleType("villa")
    fake.OUT, fake.HB_EPS, fake.EPSF, fake.EXT_T, fake.WALLS = dict(depth=O["depth"]), O["eps"], dict(out=O["epsf_out"]), O["t_out"], O["walls"]
    sys.modules["villa"] = fake
    import numpy as np
    s1 = types.ModuleType("claude_p1_score4"); s1.Dp, s1.WL = O["depth"], []              # the old scorer holds a true plan
    s1.near = lambda a, U, m: np.any([(a > u[0] - m) & (a < u[1] + m) for u in U] + [np.zeros(len(a), bool)], 0)
    sys.modules["claude_p1_score4"] = s1
    for f, h in FROZEN.items():
        assert hashlib.sha256(open(f, "rb").read()).hexdigest().startswith(h), f"{f} is not the frozen file"
    def check():
        bad = sorted({p for p in opened if os.path.basename(p).startswith(("villa", "truth_"))})
        assert not bad, f"radar step opened a plan file: {bad}"
        return len(opened)
    return O, check


def no_reload(*mods):
    same = types.SimpleNamespace(reload=lambda m: m)
    for m in mods: m.importlib = same


def maps(villa, pair, work):
    """One direction's level maps, computed now from the scans."""
    O, check = blind(villa)
    os.environ["MAPS"] = work
    import numpy as np, crane_factory as F, crane_controls as C
    no_reload(F, C); F.ns["importlib"] = sys.modules["crane_factory"].importlib
    if pair == "we":
        import claude_own_level as L
        L.maps(villa)
    else:
        import claude_wall_rule_fb as FB
        no_reload(FB); FB.maps(villa)
    print(f"  {pair} maps made; {check()} files opened, no plan file among them")


def fox(villa, work):
    O, check = blind(villa)
    import numpy as np, crane_factory as F, crane_controls as C, things_score as T
    no_reload(F, C); F.ns["importlib"] = F.importlib
    src = open("sim/lab/fox_box.py").read()
    T.house_from_villa = lambda v_: dict(W=15.0, D=O["depth"], pieces=[])
    ns = {"__name__": "fox_box", "__file__": os.path.abspath("sim/lab/fox_box.py")}
    sys.argv = ["fox_box.py", "pict", villa, "west", work]
    exec(compile(src.split('if mode == "pict":')[0], "fox_box.py", "exec"), ns)
    boxes = []
    for s in ("west", "east"): ns["pict"](s, work)
    marks = ns["wall_marks"]()
    for s in ("west", "east"):
        for q in ns["boxes"](np.load(f"{work}/box_{villa}_{s}.npz"), s, ns["LIMIT"], marks):
            x = q["d"] if s == "west" else 15.0 - q["d"] - .5
            boxes.append({"x": round(float(x), 2), "y": round(float(q["a"]), 2), "w": .5, "d": round(float(max(q["b"] - q["a"], .2)), 2), "sure": "maybe"})
    json.dump(boxes, open(f"{work}/fox.json", "w"))
    print(f"  Fox: {len(boxes)} low things; {check()} files opened, no plan file among them")


SLOTS = (("doors", "mole", "doors", "doors_searched", ("from", "to", "sure", "state")), ("things", "fox", "boxes", "boxes_searched", ("x", "y", "w", "d", "sure")),
         ("people", "crow", "people", "people_searched", ("at", "sure", "r")), ("upstairs", "crane", "walls", "walls_searched", ("from", "to", "sure")))


def radar(villa, work):
    O, check = blind(villa)
    import numpy as np, claude_wall_rule as R, crane_factory as F, crane_controls as C
    Dp = O["depth"]
    have = lambda *ss: all(os.path.exists(scan(villa, s)) for s in ss)
    parts = {"walls west-east": "not searched", "walls front-back": "not searched", "doors": "not searched", "low things": "not searched",
             "people": "not searched", "upstairs": "not searched"}
    walls, apart, stands, marks = [], [], [], {}
    import lynx_merge as J
    for pair, key, file, ka, kb, sides in (("we", "walls west-east", f"AwAe_{villa}", "Aw", "Ae", ("west", "east")), ("fb", "walls front-back", f"FB_{villa}", "a", "b", ("front", "back"))):
        if not have(*sides): continue
        q = np.load(f"{work}/{file}.npz"); u = q["u"]
        lim, M = R.draw(u, q["v"], q[ka], q[kb])
        i, j = np.nonzero(C.on_at(np.maximum(q[ka], q[kb]), lim))           # the same cells, in the same order, as draw()
        assert len(i) == len(M) and all(a == k for a, (k, _) in zip(i, M))
        M = [(int(k), float(p)) for k, p in M]; lines = []
        for n, side in enumerate(sides):
            runs = []
            for k, p in sorted(m for m, a, b in zip(M, i, j) if int(q[ka][a, b] < q[kb][a, b]) == n):
                for r in runs:
                    if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1: r.append((k, p)); break
                else: runs.append([(k, p)])
            lines += [(side, round(float(np.median([p for _, p in r])), 2), round(float(u[r[0][0]] - .05), 2), round(float(u[r[-1][0]] + .05), 2)) for r in runs]
        as_wall = lambda L: [{"from": [at, a], "to": [at, b], "sure": "maybe"} if pair == "we" else {"from": [a, at], "to": [b, at], "sure": "maybe"} for _, at, a, b in L]
        joined = J.join(lines)
        walls += as_wall(joined); apart += as_wall(lines)
        marks[pair] = {"u": [float(x) for x in u], "m": M, "limit_db": float(lim)}
        parts[key] = f"searched (frozen wall rule, limit {lim:.1f} dB)"
    for side in SIDES:
        if not have(side): continue
        ts = np.load(scan(villa, side))["tx"][:, 0]; end = Dp if side in ("west", "east") else 15.
        for t in np.arange(max(ts.min(), 0), min(ts.max(), end) + .01, 1.5):
            t = round(float(t), 2); stands.append(dict(west=[-1., t], east=[16., t], front=[t, -1.], back=[t, round(Dp + 1, 2)])[side])
    searched = bool(marks)
    ground = dict(searched=searched, walls=walls, doors=[], boxes=[], people=[], doors_searched=False, boxes_searched=False, people_searched=False,
                  not_searched=[dict(x=0, y=0, w=15, d=.5), dict(x=0, y=round(Dp - .5, 2), w=15, d=.5)] if searched else [])
    up = dict(searched=False, walls=[], doors=[], boxes=[], people=[], walls_searched=False, doors_searched=False, boxes_searched=False, people_searched=False)
    if os.path.exists(f"{work}/fox.json"):
        ground["boxes"], ground["boxes_searched"], parts["low things"] = json.load(open(f"{work}/fox.json")), True, "searched (Fox)"
    for kind, who, item, flag, keys in SLOTS:
        found = [f for f in (f"docs/debate/agents/{who}/{kind}_marks_{villa}.json", f"results/neon/{kind}_marks_{villa}.json") if os.path.exists(f)]
        if not found: continue
        got = []
        for name, fl in json.load(open(found[0]))["floors"].items():
            dst = dict(ground=ground, upstairs=up).get(name)
            if dst is None or not fl.get("searched", True) or (kind == "upstairs" and name != "upstairs"): continue
            dst[item] = [{q: m[q] for q in keys if q in m} for m in fl.get(item, [])]; dst[flag] = True; dst["searched"] = True; got.append(name)
        if got: parts[{"things": "low things"}.get(kind, kind)] = f"searched ({found[0]}) on " + " and ".join(got)
    left_out = 0
    if searched:                                              # nothing is drawn as found inside a strip that says 'not searched'
        kept = []
        for b in ground["boxes"]:
            if not .5 <= b["y"] + b["d"] / 2 <= Dp - .5: left_out += 1; continue
            lo, hi = max(b["y"], .5), min(b["y"] + b["d"], round(Dp - .5, 2))
            kept.append(dict(b, y=round(lo, 2), d=round(hi - lo, 2)))
        ground["boxes"] = kept
        if left_out: parts["low things"] += f"; {left_out} left out, they lay in the strips marked not searched"
    if not up["searched"]: up = dict(searched=False)
    two = searched and len(marks) < 2
    stamp = [time.strftime("%H:%M", time.localtime(os.path.getmtime(scan(villa, s)))) for s in SIDES if have(s)]
    note = ("Test on other simulated houses: walls are often missed, and lines run across doorways. "
            "Lines are drawn 15 cm nearer than the echo; the outer wall's make is taken as known." if searched else "")
    tag = "PRACTICE house, the wall rule was set on it" if villa in ("G502", "G503", "G504") else "no setting was tuned on this house"
    out = dict(status="simulated", scanned_at=(max(stamp) if stamp else "not scanned") + f" ({villa}: {tag}; garden echo left out by a simulator trick)",
               house=dict(width=15, depth=round(Dp, 2)), officer=[7.5, -3], stands=stands, floors=dict(ground=ground, upstairs=up),
               not_looked=["walls from two sides only"] if two else [], parts=parts, shift_note=note, marks=marks, lines_before_join=apart)
    json.dump(out, open(f"{OUTDIR}/radar_{villa}.json", "w"), indent=1, sort_keys=True)
    print(f"radar step: {len(walls)} wall pieces, {len(ground['doors'])} doors, {len(ground['boxes'])} things; {check()} files opened, no plan file among them")
    for k, v in parts.items(): print(f"  {k}: {v}")


def draw(villa):
    """Heron's program with one wrapper: the walls note gets its own sentence, and 'people' is left to the headline so it is not said twice."""
    import fig_officer_view as G
    base = G.not_looked
    def notes(d):
        q = json.loads(json.dumps(d))
        for fl in q["floors"].values(): fl.pop("people_searched", None)
        two = "walls from two sides only" in q.get("not_looked", [])
        q["not_looked"] = [x for x in q.get("not_looked", []) if x != "walls from two sides only"]
        return " ".join(x for x in ("Walls: listened from two sides only." if two else "", base(q)) if x)
    G.not_looked = notes
    data = json.load(open(f"{OUTDIR}/view_{villa}.json")); G.check(data)
    for name, (w, u, two) in {"390": (780, 2, False), "1440": (1440, 1, True)}.items():
        for page, make in (("page1", G.officer_page), ("page2", G.check_page)):
            make(data, w, u, two).save(f"{OUTDIR}/officer_{villa}_{page}_{name}.png")
    print(G.screen_line(data), "|", notes(data))


def truth(villa, truth_from):
    os.environ.update(HARD="1", VILLA=truth_from, SIDE="west"); import villa as V
    d = json.load(open(f"{OUTDIR}/radar_{villa}.json"))
    def seg(w, a, b): return {"from": [a, w["at"]] if w["axis"] == "x" else [w["at"], a], "to": [b, w["at"]] if w["axis"] == "x" else [w["at"], b]}
    def floor_walls(up):
        ws, ds = [], []
        for w in V.WALLS:
            if w.get("grp") != "in" or (w["z"][0] > .1) != up: continue
            cuts = [w["a"]] + [c for p in sorted(w["doors"]) for c in p] + [w["b"]]
            ws += [dict(seg(w, a, b), sure="sure") for a, b in zip(cuts[::2], cuts[1::2]) if b - a > .05]
            ds += [dict(seg(w, a, b), state="unknown") for a, b in w["doors"]]
        return ws, ds
    ws, ds = floor_walls(False); uw, ud = floor_walls(True)
    bx = [dict(x=q["box"][0], y=q["box"][2], w=q["box"][1] - q["box"][0], d=q["box"][3] - q["box"][2], name=q["cls"]) for q in V.FURNITURE
          if q["cls"] not in ("door", "gate", "car") and q["box"][4] < .5 and -.05 < q["box"][0] < 15 and -.05 < q["box"][2] < V.OUT["depth"]]
    import crane_controls as C, proof_edge_rule as E, claude_wall_rule_fb as FB, numpy as np
    W = C.plan(truth_from); score = []
    for pair, name, ax in (("we", "front to back", "y"), ("fb", "left to right", "x")):
        if pair not in d["marks"]: score.append(f"Walls {name}: not searched."); continue
        u, M = np.array(d["marks"][pair]["u"]), [(k, p) for k, p in d["marks"][pair]["m"]]
        f = (lambda m: E.score(u, W, M, m)) if pair == "we" else (lambda m: FB.score(u, [w for w in W if w["axis"] == "x"], M, m))
        shown, wrong = f(0.)[:2]
        score.append(f"Walls {name}: {shown:.2f} of the true wall length shown, {wrong:.2f} of the drawn length wrong, {len(M) / 10:.1f} m drawn. Same lines against walls moved 1 m: {f(1.)[0]:.2f} shown.")
    d["score"] = score
    for pair, name, ax in (("we", "front to back", "y"), ("fb", "left to right", "x")):
        if pair not in d["marks"]: continue
        u = np.array(d["marks"][pair]["u"]); out = []
        for label, segs in (("as two sides drew them", d["lines_before_join"]), ("joined", d["floors"]["ground"]["walls"])):
            M = []
            for g in segs:
                (x0, y0), (x1, y1) = g["from"], g["to"]
                if (abs(x1 - x0) < .01) != (pair == "we"): continue
                a, b, at = (y0, y1, x0) if pair == "we" else (x0, x1, y0)
                M += [(int(k), at) for k in np.flatnonzero((u > a) & (u < b))]
            r = E.score(u, W, M) if pair == "we" else FB.score(u, [w for w in W if w["axis"] == "x"], M)
            out.append(f"{label} {r[0]:.2f} shown, {r[1]:.2f} wrong, {len(M) / 10:.1f} m")
        d["score"].append(f"Lines on this picture, walls {name}: " + "; ".join(out) + ".")
    json.dump(dict(status="simulated", scanned_at=d["scanned_at"], house=d["house"], officer=d["officer"], stands=[], floors={"ground": dict(walls=ws, doors=ds, boxes=bx, people=[]), "upstairs": dict(walls=uw, doors=ud, boxes=[], people=[])}),
              open(f"{OUTDIR}/truth_{truth_from}.json", "w"), indent=1)
    print("  " + "\n  ".join(d["score"]))
    d["truth"] = {"ground": dict(walls=ws, doors=ds, boxes=bx, people=[]), "upstairs": dict(walls=uw, doors=ud, boxes=[], people=[])}
    name = f"view_{villa}" if truth_from == villa else f"swaptest_{villa}"      # a swap test must never overwrite the real view
    json.dump(d, open(f"{OUTDIR}/{name}.json", "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    args = sys.argv[1:]
    if args[0] == "--step":
        step, villa, extra = args[1], args[2], args[3:]
        if step == "outside": outside(villa)
        elif step == "maps": maps(villa, extra[0], extra[1])
        elif step == "fox": fox(villa, extra[0])
        elif step == "radar": radar(villa, extra[0])
        elif step == "draw": draw(villa)
        else: truth(villa, extra[0])
    else:
        villa = args[0]; truth_from = args[args.index("--truth-from") + 1] if "--truth-from" in args else villa
        def run(*a): subprocess.run(["/home/hex/ai-bridge/slot.sh", sys.executable, "-W", "ignore", os.path.abspath(__file__), "--step", *a], check=True)
        work = tempfile.mkdtemp(prefix="lynx_maps_")
        try:
            run("outside", villa)
            for pair, sides in (("we", ("west", "east")), ("fb", ("front", "back"))):
                if all(os.path.exists(scan(villa, s)) for s in sides): run("maps", villa, pair, work)
            if all(os.path.exists(scan(villa, s, "low_v1_base")) for s in ("west", "east")): run("fox", villa, work)
            run("radar", villa, work); run("truth", villa, truth_from)
            sha = hashlib.sha256(open(f"{OUTDIR}/radar_{villa}.json", "rb").read()).hexdigest()
            print(f"radar part sha256 {sha[:16]} (truth panel from {truth_from})")
            if truth_from == villa: run("draw", villa)
        finally:
            shutil.rmtree(work)
