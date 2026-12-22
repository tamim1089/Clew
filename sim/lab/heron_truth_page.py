"""app/live_vs_truth.html: left what the radar drew from 20 m, right the real plan, same angle. Simulated.
    python3 sim/lab/heron_truth_page.py results/neon/raw_hollow_G50[135]_*_far20_*_aim.npz     (converts, then draws)
    python3 sim/lab/heron_truth_page.py G502                                                  (from a view already made)
With more than two houses only the best and the worst are shown, houses nobody tuned on first.
The true plan is read here for the right-hand picture and the scores; it goes into this page only, never into a view JSON."""
import os, re, sys, json, math, subprocess

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
NAME = re.compile(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz$")
PRACTICE = ("G502", "G503", "G504")
args = sys.argv[1:]
files = [a for a in args if a.endswith(".npz")]
houses = sorted({NAME.search(f).group(1) for f in files} | {a for a in args if not a.endswith(".npz")})
assert houses, __doc__
assert not any(re.fullmatch(r"G4(0\d|[1-3]\d|40)", h) for h in houses), "G401 to G440 are the final exam and are not opened here"
if files:
    subprocess.run([sys.executable, "sim/lab/heron_far_json.py", *files], check=True)
os.environ.update(HARD="1", VILLA=houses[0], SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import importlib, villa as V

YAW, TILT, SCALE = -0.42, 1.0, 30.0


def score(view, plan, up):
    """metres: ground wall shown, ground wall, drawn, drawn on a ground wall, drawn on an upstairs wall only."""
    drawn = []
    for w in view["floors"]["ground"].get("walls", []):
        (ax, ay), (bx, by) = w["from"], w["to"]
        x = abs(by - ay) < abs(bx - ax); k = 0 if x else 1
        a, b = sorted((w["from"][k], w["to"][k]))
        gaps = [sorted((g[0][k], g[1][k])) for g in w.get("gaps", [])]
        u = a + .05
        while u < b:
            if not any(p < u < q for p, q in gaps):
                drawn.append(("x" if x else "y", ay if x else ax, u))
            u += .1
    on = lambda W, ax, at, u: any(q["axis"] == ax and abs(q["at"] - at) <= .3 and q["a"] <= u <= q["b"] for q in W)
    good = sum(on(plan, *d) for d in drawn); upper = sum(on(up, *d) and not on(plan, *d) for d in drawn)
    true = shown = 0
    for q in plan:
        u = q["a"] + .05
        while u < q["b"]:
            if not any(p <= u <= r for p, r in q.get("doors", [])):
                true += 1
                shown += any(ax == q["axis"] and abs(at - q["at"]) <= .2 and abs(v - u) <= .06 for ax, at, v in drawn)
            u += .1
    return [n * .1 for n in (shown, true, len(drawn), good, upper)]


def picture(view, plan=None):
    """One panel. plan=None: what the radar drew."""
    W, H = view["house"]["width"], view["house"]["depth"]
    c, s = math.cos(YAW), math.sin(YAW); sp, cp = math.sin(TILT), math.cos(TILT)
    rot = lambda x, y: ((x - W / 2) * c - (y - H / 2) * s, (x - W / 2) * s + (y - H / 2) * c)
    corners = [rot(*p) for p in ((0, 0), (W, 0), (W, H), (0, H))]
    half = max(abs(p[0]) for p in corners) + .3; top = max(abs(p[1]) for p in corners) * sp + 1.3
    P = lambda x, y, z=0: (round((rot(x, y)[0] + half) * SCALE, 1), round((top - rot(x, y)[1] * sp - z * cp) * SCALE + 6, 1))
    pts = lambda L: " ".join(f"{a},{b}" for a, b in L)
    poly = lambda L, **k: f'<polygon points="{pts(L)}" ' + " ".join(f'{n.replace("_", "-")}="{v}"' for n, v in k.items()) + "/>"
    line = lambda a, b, **k: f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" ' + " ".join(f'{n.replace("_", "-")}="{v}"' for n, v in k.items()) + "/>"
    quad = lambda x0, y0, x1, y1: [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
    ground = view["floors"]["ground"]
    looked = {s_ in ("front", "back") for s_ in view["sides"]}          # True: walls left to right were looked for
    out = [poly(quad(0, 0, W, H), fill="#fff" if len(looked) == 2 or plan is not None else "url(#stripe)", stroke="#111", stroke_width=1.2)]
    for r in ground.get("not_searched", []):
        out.append(poly(quad(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["d"]), fill="#c4c4c4", stroke="none"))
    for r in ground.get("blind", []):
        out.append(poly(quad(r["x"], r["y"], r["x"] + r["w"], r["y"] + r["d"]), fill="#c4c4c4", stroke="none"))
    out.append(line(P(0, 0), P(W, 0), stroke="#111", stroke_width=5))

    def wall(a, b, two, door=False, grey=False):
        ink = "#8a8a8a" if grey else "#111"
        face = [P(*a), P(*b), P(*b, 1.3), P(*a, 1.3)]
        fill = "#bbb" if grey else "#111" if two else "#d9d9d9"
        dash = {} if two or grey else {"stroke_dasharray": "7 4"}
        return (poly(face, fill=fill, fill_opacity=1, stroke="none") + line(face[0], face[1], stroke=ink, stroke_width=5, **dash)
                + line(face[3], face[2], stroke=ink, stroke_width=2.4, **dash))

    items = []
    if plan is None:
        for w in ground.get("walls", []):
            x = abs(w["to"][1] - w["from"][1]) < abs(w["to"][0] - w["from"][0]); k = 0 if x else 1
            fixed = w["from"][1 - k]
            at = lambda v: (v, fixed) if x else (fixed, v)
            marks = sorted([w["from"][k], w["to"][k]] + [p[k] for g in w.get("gaps", []) for p in g])
            for lo, hi in zip(marks, marks[1:]):
                mid = (lo + hi) / 2
                if any(min(g[0][k], g[1][k]) < mid < max(g[0][k], g[1][k]) for g in w.get("gaps", [])):
                    items.append((rot(*at(mid))[1], line(P(*at(lo), 1.3), P(*at(hi), 1.3), stroke="#111", stroke_width=2, stroke_dasharray="2 5")))
                else:
                    items.append((rot(*at(mid))[1], wall(at(lo), at(hi), w.get("two"))))
    else:
        for q in plan:
            x = q["axis"] == "x"
            at = lambda v: (v, q["at"]) if x else (q["at"], v)
            cuts = sorted(q.get("doors", []))
            marks = [q["a"]] + [v for d in cuts for v in d] + [q["b"]]
            for i, (lo, hi) in enumerate(zip(marks, marks[1:])):
                if i % 2:
                    items.append((rot(*at((lo + hi) / 2))[1], line(P(*at(lo)), P(*at(hi)), stroke="#111", stroke_width=1.5, stroke_dasharray="2 3")))
                    continue
                n = max(1, round(hi - lo))
                for j in range(n):
                    a, b = lo + (hi - lo) * j / n, lo + (hi - lo) * (j + 1) / n
                    mx, my = at((a + b) / 2)
                    lost = any(r["across"] == x and (r["y"] <= my <= r["y"] + r["d"] if x else r["x"] <= mx <= r["x"] + r["w"]) for r in ground.get("blind", []))
                    items.append((rot(mx, my)[1], wall(at(a), at(b), True, grey=lost or x not in looked)))
    out += [t for _, t in sorted(items, key=lambda i: -i[0])]
    foot = P(W / 2, 0)
    out.append(f'<text x="{foot[0]}" y="{(2 * top - 1.3) * SCALE + 38:.0f}" text-anchor="middle">street side</text>')
    return f'<svg viewBox="0 0 {2 * half * SCALE:.0f} {(2 * top - 1.3) * SCALE + 48:.0f}" role="img">{"".join(out)}</svg>'


rows = []
for h in houses:
    path = f"docs/debate/agents/heron/far/view_{h}_far20.json"
    view = json.load(open(path))
    os.environ.update(VILLA=h); importlib.reload(V)
    inner = [w for w in V.WALLS if w.get("grp") == "in"]
    plan = [w for w in inner if w["z"][0] < .1]; up = [w for w in inner if w["z"][0] > 3]
    shown, true, drawn, good, upper = score(view, plan, up)
    r, p = shown / max(true, .1), good / max(drawn, .1)
    rows.append(dict(h=h, view=view, plan=plan, mark=2 * r * p / max(r + p, 1e-9),
                     text=f"Shown {shown:.1f} of {true:.1f} m of ground floor wall. Drawn {drawn:.1f} m: {good:.1f} m on a ground floor wall, "
                          f"{upper:.1f} m on an upstairs wall only, {max(drawn - good - upper, 0):.1f} m where there is no wall."))
rows.sort(key=lambda r: (r["h"] in PRACTICE, -r["mark"]))
fresh = [r for r in rows if r["h"] not in PRACTICE]
pool = fresh if len(fresh) >= 2 else rows
pick = [max(pool, key=lambda r: r["mark"]), min(pool, key=lambda r: r["mark"])] if len(rows) > 1 else rows
body = []
for i, r in enumerate(pick):
    v = r["view"]
    kind = ("a practice house: the wall rule was tuned on it" if r["h"] == "G502" else
            "an older practice house: this wall rule was not tuned on it" if r["h"] in PRACTICE else "no setting was tuned on this house")
    place = "" if len(pick) < 2 else f"{'Best' if i == 0 else 'Worst'} of {len(pool)}: "
    sides = " and ".join(v["sides"])
    body.append(f'<h2>{place}house {r["h"]}, {kind}</h2><p>Scanned from: {sides}. {r["text"]}'
                + (" Back half of the house: being recalculated." if v.get("redo") else "") + "</p>"
                + f'<div class="pair"><figure><figcaption>What the radar drew</figcaption>{picture(v)}</figure>'
                + f'<figure><figcaption>The real plan</figcaption>{picture(v, r["plan"])}</figure></div>')
page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clew: radar beside the real plan</title>
<style>
  body { margin: 0; padding: 12px; background: #fff; color: #111; font: 17px/1.4 "Times New Roman", "Liberation Serif", serif; }
  h1 { font-size: 22px; font-weight: 600; margin: 0 0 6px; }
  h2 { font-size: 19px; font-weight: 600; margin: 18px 0 4px; }
  p { margin: 0 0 8px; max-width: 70em; }
  .pair { display: grid; grid-template-columns: 1fr; gap: 12px; max-width: 1400px; }
  figure { margin: 0; }
  figcaption { font-weight: 600; }
  svg { display: block; width: 100%; height: auto; font: 30px "Times New Roman", serif; fill: #111; }
  @media (min-width: 900px) { body { padding: 20px 28px; } .pair { grid-template-columns: 1fr 1fr; } }
</style></head><body>
<svg width="0" height="0" style="position:absolute"><defs><pattern id="stripe" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#fff"/><line x1="4" y1="0" x2="4" y2="8" stroke="#999" stroke-width="1.2"/></pattern></defs></svg>
<h1>What the radar drew from 20 m, beside the real plan (simulated)</h1>
<p>Left: dashed is a wall, and a door in it can't be seen; dotted is a gap that was not seen. Right: solid walls, with doorways as dotted floor lines. Grey: not looked at, so a wall there would be missed or was not read. Stripes: walls running front to back were not looked for. Ground floor only. No person mark means not heard. Someone may be there.</p>
""" + "\n".join(body) + "\n</body></html>\n"
open("app/live_vs_truth.html", "w").write(page)
print("app/live_vs_truth.html:", ", ".join(f"{r['h']} {r['mark']:.2f}" for r in rows), "| shown:", ", ".join(r["h"] for r in pick))
