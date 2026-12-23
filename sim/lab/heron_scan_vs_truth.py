"""What the radar shows from 20 m beside the real house, ground floor and upstairs, same scale, same view. Simulated.
    python3 sim/lab/heron_scan_vs_truth.py results/neon/raw_hollow_G50*_far20_pole_aim.npz
Any list of scans; one section per house. Lines, floor tags and the all-depth score come from Crane's crane_far_v4.py
(run here through slot.sh, again only when a scan is newer than the last run). A line in a grey strip is not drawn and not counted.
Writes docs/pictures/scan_vs_truth_20m.html and .png. The true plan is read here for judging and for the right-hand plans only."""
import os, re, sys, json, subprocess, shutil

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
NAME = re.compile(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz$")
CACHE = "/tmp/claude-1000/s/314614984985/scratchpad/svt"
NEAR, SURE, DEEP = 1.2, 8.0, 10.0               # metres behind the scanned face: not read / trusted / marginal up to / grey beyond
RED = "#b3001b"
PRACTICE = ("G502", "G503", "G504")
files = sys.argv[1:]
assert files and all(NAME.search(f) and os.path.exists(f) for f in files), __doc__
assert not any(re.fullmatch(r"G4(0\d|[1-3]\d|40)", NAME.search(f).group(1)) for f in files), "G401 to G440 are the final exam and are not opened here"
os.makedirs(CACHE, exist_ok=True)


def crane(f):
    """Crane's scorer on one scan: its lines and its printed score."""
    h, side, kind = NAME.search(f).groups()
    lines, said = f"docs/debate/agents/crane/far_lines_{h}_{side}_{kind}.json", f"{CACHE}/{os.path.basename(f)}.txt"
    newest = max(os.path.getmtime(f), os.path.getmtime("sim/lab/crane_far_v4.py"))
    if not (os.path.exists(said) and os.path.exists(lines) and os.path.getmtime(said) > newest):
        r = subprocess.run(["/home/hex/ai-bridge/slot.sh", sys.executable, "sim/lab/crane_far_v4.py", f], capture_output=True, text=True)
        assert r.returncode == 0, f"crane_far_v4.py failed on {f} (code {r.returncode}):\n{r.stderr[-1500:]}"
        open(said, "w").write(r.stdout)
    text = open(said).read()
    m = re.search(r"both floors: SHOWN ([\d.]+) of all ([\d.]+) m .*?wrong ([\d.]+) of ([\d.]+) m", text)
    import numpy as np
    return dict(side=side, kind=kind, lines=json.load(open(lines)), heard="NOT HEARD" not in text,
                score=[float(x) for x in m.groups()], gap=float(np.load(f)["dist"]) - 20.0, fault="short_edges" not in np.load(f).files, dist=float(np.load(f)["dist"]))


houses = {}
for f in files:
    houses.setdefault(NAME.search(f).group(1), []).append(crane(f))

os.environ.update(HARD="1", VILLA=next(iter(houses)), SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import importlib, villa as V

across = lambda side: side in ("front", "back")           # True: this side reads walls that run left to right


def strips(scan, W, D):
    """depth intervals behind the scanned face, in house metres: (grey from, to) and (marginal from, to)"""
    g, end = scan["gap"], D if across(scan["side"]) else W
    grey = [(0, NEAR), (g - .25, g + .25), (2 * g - .25, 2 * g + .25), (DEEP, max(end, DEEP))]
    marg = [(SURE, DEEP)]
    flip = scan["side"] in ("east", "back")
    turn = lambda L: [(max(0, end - b), min(end, end - a)) if flip else (max(0, a), min(end, b)) for a, b in L]
    return [(a, b) for a, b in turn(grey) if b > a], [(a, b) for a, b in turn(marg) if b > a]


def judge(scans, walls, floor, W, D):
    """bits of drawn lines (0.1 m each) sorted right / other floor / wrong, and bits of real walls sorted found / missed / grey."""
    drawn, seen = [], set()
    for s in scans:
        x = across(s["side"])
        for m in s["lines"]:
            if (m["floor"] == "upstairs") != (floor == "up"):
                continue
            depth = m["v"]
            at = (D if x else W) - depth if s["side"] in ("east", "back") else depth
            grey = not (NEAR <= depth <= DEEP) or min(abs(depth - s["gap"]), abs(depth - 2 * s["gap"])) <= .25
            if grey:
                continue                                  # cannot tell there: not shown
            key = (x, round(at, 1), round(m["u"], 1))
            if key in seen:
                continue
            seen.add(key)
            hit = lambda group: [w for w in walls[group] if (w["axis"] == "x") == x and abs(w["at"] - at) <= .3 and w["a"] < m["u"] < w["b"]
                                 and not any(p <= m["u"] <= q for p, q in w.get("doors", []))]
            unseen = lambda w: any(a <= w["at"] <= b for a, b in strips(s, W, D)[0])
            own, other = hit(floor), hit("up" if floor == "ground" else "ground")
            if (own or other) and all(unseen(w) for w in own + other):
                continue                                  # its only wall lies in a strip declared unseen: not judged
            drawn.append((x, at, m["u"], "right" if any(not unseen(w) for w in own) else "floor" if any(not unseen(w) for w in other) else "wrong", m["floor"]))
    real = []
    for w in walls[floor]:
        x = w["axis"] == "x"
        mine = [s for s in scans if across(s["side"]) == x]
        u = w["a"] + .05
        while u < w["b"]:
            if not any(p <= u <= q for p, q in w.get("doors", [])):
                lost = not mine or all(any(a <= w["at"] <= b for a, b in strips(s, W, D)[0]) for s in mine)
                found = any(dx == x and abs(at - w["at"]) <= .2 and abs(du - u) <= .06 for dx, at, du, _, _ in drawn)
                real.append((x, w["at"], u, "grey" if lost else "found" if found else "missed"))
            u += .1
    return drawn, real


def runs(bits):
    """joins neighbouring 0.1 m bits of one class at one depth: (across, depth, from, to, class)"""
    out = []
    for x, at, u, c, *_ in sorted(bits, key=lambda b: (b[0], b[3], round(b[1], 1), b[2])):
        r = out[-1] if out else None
        if r and r[0] == x and r[4] == c and abs(r[1] - at) <= .1 and u - r[3] <= .12:
            r[3] = u + .05
        else:
            out.append([x, at, u - .05, u + .05, c])
    return out


S = 40.0                                                   # drawing units per metre in every plan


def plan(scans, bits, walls, floor, W, D, radar):
    pad, foot = 2.5, 2.0
    top = pad if any(s["side"] == "back" for s in scans) else .2
    vw, vh = (W + 2 * pad) * S, (D + top + foot) * S
    X = lambda x: round((x + pad) * S, 1)
    Y = lambda y: round((D + top - y) * S, 1)
    rect = lambda x0, x1, y0, y1, extra: f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" {extra}/>'
    def seg(x, at, a, b, extra):
        p, q = ((X(a), Y(at)), (X(b), Y(at))) if x else ((X(at), Y(a)), (X(at), Y(b)))
        return f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" {extra}/>'
    o = []
    if radar:                                              # grey by how many wall directions cannot be told there
        def blind(o_x, depth_axis_value):
            mine = [s for s in scans if across(s["side"]) == o_x]
            return not mine or all(any(a <= depth_axis_value <= b for a, b in strips(s, W, D)[0]) for s in mine)
        def cuts(o_x, end):
            return sorted({0, end} | {v for s in scans if across(s["side"]) == o_x for ab in strips(s, W, D)[0] for v in ab if 0 < v < end})
        xs, ys = cuts(False, W), cuts(True, D)
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                bx, by = blind(False, (x0 + x1) / 2), blind(True, (y0 + y1) / 2)      # front-back walls, left-right walls
                if bx or by:
                    o.append(rect(x0, x1, y0, y1, f'fill="{"#b4b4b4" if bx and by else "url(#flat)" if bx else "url(#upright)"}" shape-rendering="crispEdges"'))
        for s in scans:                                    # beyond this dashed line a line is marginal
            end = D if across(s["side"]) else W
            at = end - SURE if s["side"] in ("east", "back") else SURE
            o.append(seg(across(s["side"]), at, 0, W if across(s["side"]) else D, 'stroke="#111" stroke-width="2" stroke-dasharray="3 9"'))
    o.append(rect(0, W, 0, D, 'fill="none" stroke="#111" stroke-width="3"'))
    drawn, real = bits
    if radar:
        for x, at, a, b, c in runs(drawn):
            if c == "right":
                o.append(seg(x, at, a, b, 'stroke="#111" stroke-width="11"'))
            elif c == "floor":
                o.append(seg(x, at, a, b, 'stroke="#111" stroke-width="11" stroke-dasharray="7 6"'))
            else:
                o.append(seg(x, at, a, b, f'stroke="{RED}" stroke-width="3"'))
                u = a + min(.12, (b - a) / 2)
                while u < b + .001:
                    cx, cy = (X(u), Y(at)) if x else (X(at), Y(u))
                    o.append(f'<path d="M{cx - 8} {cy - 8}l16 16M{cx - 8} {cy + 8}l16 -16" stroke="{RED}" stroke-width="4" fill="none"/>')
                    u += .45
    else:
        looked = {across(s["side"]) for s in scans}
        for w in walls[floor]:                             # walls no scan looks for: a thin grey line
            x = w["axis"] == "x"
            if x not in looked:
                o.append(seg(x, w["at"], w["a"], w["b"], 'stroke="#8c8c8c" stroke-width="5"'))
        for x, at, a, b, c in runs(real):
            if c == "found":
                o.append(seg(x, at, a, b, 'stroke="#111" stroke-width="11"'))
            elif c == "missed":
                o.append(seg(x, at, a, b, 'stroke="#111" stroke-width="13"') + seg(x, at, a, b, 'stroke="#fff" stroke-width="7"'))
            elif x in looked:
                o.append(seg(x, at, a, b, 'stroke="#8c8c8c" stroke-width="5"'))
    if radar:                                              # where the men stand: an arrow from that side
        for i, s in enumerate(scans):
            side = s["side"]
            x0, y0, x1, y1 = {"west": (-pad, D / 2, -.15, D / 2), "east": (W + pad, D / 2, W + .15, D / 2),
                              "front": (W / 2, -foot, W / 2, -.15), "back": (W / 2, D + pad, W / 2, D + .15)}[side]
            o.append(f'<line x1="{X(x0)}" y1="{Y(y0)}" x2="{X(x1)}" y2="{Y(y1)}" stroke="#111" stroke-width="6" marker-end="url(#head)"/>')
            tx, ty, an = {"west": (-pad + .05, D / 2 + .55, "start"), "east": (W + pad - .05, D / 2 + .55, "end"),
                          "front": (W / 2 - .3, -1.3, "end"), "back": (W / 2 - .3, D + 1.0, "end")}[side]
            o.append(f'<text x="{X(tx)}" y="{Y(ty)}" text-anchor="{an}">man {i + 1}</text>')
    def say(x, y, words, anchor="middle"):
        o.append(f'<text class="tag" x="{X(x)}" y="{Y(y)}" text-anchor="{anchor}">{words}</text>')
    if radar:                                              # named where they stand
        if any(s["side"] == "front" for s in scans):
            say(.2, SURE - .65, "unsure beyond 8 m", "start")
        if any(s["side"] == "west" for s in scans):
            say(12.45, 3.3, "striped: walls"); say(12.45, 2.4, "that way only")
        other = [r for r in runs(drawn) if r[4] == "floor"]
        if other:
            x, at, a, b, _ = max(other, key=lambda r: r[3] - r[2])
            say(*(((a + b) / 2, at + .3, "other floor") if x else (at - .25, (a + b) / 2, "other floor", "end")))
    else:
        off = [r for r in runs(real) if r[4] == "grey"]
        if off:
            x, at, a, b = min(off, key=lambda r: (r[0], r[2], -r[1]))[:4]      # an upright one, lowest down: free room beside it
            if x:
                say((a + b) / 2, at + .3, "not judged")
            else:
                say(at + .1, a + 1.2, "not", "start"); say(at + .1, a + .4, "judged", "start")
    o.append(f'<text x="{X(W / 2 + (2.2 if any(s["side"] == "front" for s in scans) else 0))}" y="{Y(-1.3)}" text-anchor="middle">street</text>')
    return f'<svg viewBox="0 0 {vw:.0f} {vh:.0f}" role="img" aria-label="{"radar" if radar else "real plan"}, {floor}">{"".join(o)}</svg>'


def site(scans, W, D, gaps):
    """to scale: house, garden wall and where each man stands"""
    pts = []
    for s in scans:
        d = s["dist"]
        pts.append({"west": (-d, D / 2), "east": (W + d, D / 2), "front": (W / 2, -d), "back": (W / 2, D + d)}[s["side"]])
    xs = [-gaps["west"], W + gaps["east"]] + [p[0] for p in pts]
    ys = [-gaps["front"], D + gaps["back"]] + [p[1] for p in pts]
    L, R, F, B = min(xs) - 3, max(xs) + 6, min(ys) - 4.5, max(ys) + 1.5
    k = 12.0
    X = lambda x: round((x - L) * k, 1)
    Y = lambda y: round((B - y) * k, 1)
    box = lambda x0, x1, y0, y1, e: f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1 - x0) * k:.1f}" height="{(y1 - y0) * k:.1f}" {e}/>'
    o = [box(-gaps["west"], W + gaps["east"], -gaps["front"], D + gaps["back"], 'fill="none" stroke="#111" stroke-width="2"'),
         box(0, W, 0, D, 'fill="#fff" stroke="#111" stroke-width="4"'),
         f'<text x="{X(W / 2)}" y="{Y(D / 2) + 7}" text-anchor="middle">house</text>']
    for i, (s, (px, py)) in enumerate(zip(scans, pts)):
        tx, ty = {"west": (0, D / 2), "east": (W, D / 2), "front": (W / 2, 0), "back": (W / 2, D)}[s["side"]]
        o.append(f'<line x1="{X(px)}" y1="{Y(py)}" x2="{X(tx)}" y2="{Y(ty)}" stroke="#111" stroke-width="2.5" marker-end="url(#head2)"/>')
        o.append(f'<circle cx="{X(px)}" cy="{Y(py)}" r="9" fill="#111"/>')
        anchor = "start" if s["side"] == "west" else "end" if s["side"] == "east" else "middle"
        o.append(f'<text x="{X(px) + (-9 if anchor == "start" else 9 if anchor == "end" else 0)}" y="{Y(py) + 46}" text-anchor="{anchor}">man {i + 1}, {s["dist"]:.0f} m away</text>')
    return f'<svg class="site" viewBox="0 0 {(R - L) * k:.0f} {(B - F) * k:.0f}" role="img" aria-label="to scale: where the men stand">{"".join(o)}</svg>'


def key(kind, label):
    sw = {"right": '<line x1="2" y1="10" x2="42" y2="10" stroke="#111" stroke-width="7"/>',
          "floor": '<line x1="2" y1="10" x2="42" y2="10" stroke="#111" stroke-width="7" stroke-dasharray="6 5"/>',
          "wrong": f'<path d="M2 10H42M8 4l12 12M8 16l12 -12M26 4l12 12M26 16l12 -12" stroke="{RED}" stroke-width="3" fill="none"/>',
          "missed": '<line x1="2" y1="10" x2="42" y2="10" stroke="#111" stroke-width="10"/><line x1="4" y1="10" x2="40" y2="10" stroke="#fff" stroke-width="5"/>',
          "grey": '<rect x="2" y="2" width="40" height="16" fill="#b4b4b4"/>',
          "half": '<rect x="2" y="2" width="40" height="16" fill="#e8e8e8" stroke="#999"/>',
          "marg": '<line x1="2" y1="10" x2="42" y2="10" stroke="#111" stroke-width="2" stroke-dasharray="2 6"/>',
          "off": '<line x1="2" y1="10" x2="42" y2="10" stroke="#8c8c8c" stroke-width="4"/>'}[kind]
    return f'<span><svg class="sw" viewBox="0 0 44 20">{sw}</svg>{label}</span>'


sections = []
for h, scans in houses.items():
    os.environ.update(VILLA=h); importlib.reload(V)
    W, D = 15.0, float(V.OUT["depth"])
    inner = [w for w in V.WALLS if w.get("grp") == "in"]
    walls = dict(ground=[w for w in inner if w["z"][0] < .1], up=[w for w in inner if w["z"][0] > 3])
    scans.sort(key=lambda s: ("front", "west", "east", "back").index(s["side"]))
    B = {fl: judge(scans, walls, fl, W, D) for fl in ("ground", "up")}
    m = lambda n: n / 10
    found = sum(r[3] == "found" for d, real in B.values() for r in real)
    told = sum(r[3] in ("found", "missed") for d, real in B.values() for r in real)
    drawn = sum(len(d) for d, real in B.values())
    wrong = sum(b[3] != "right" for d, real in B.values() for b in d)
    one = len(scans) == 1
    practice = "practice house" if h in PRACTICE else "house no rule was tuned on"
    stamp = f"Simulated, {practice} {h}, {('one', 'two', 'three', 'four')[len(scans) - 1]} side{'' if one else 's'}"
    unknown = sum(1 for s in scans for l in s["lines"] if l["floor"] == "not known")
    def part(p):
        name, f = min((("a tenth", .1), ("a fifth", .2), ("a quarter", .25), ("a third", 1 / 3), ("half", .5), ("two thirds", 2 / 3), ("three quarters", .75)), key=lambda t: abs(t[1] - p))
        return ("under " if p < f - .02 else "over " if p > f + .02 else "about ") + name
    title = (f"In the practice house the radar finds {part(found / max(told, 1))} of the walls, and {part(wrong / max(drawn, 1))} of its lines are wrong"
             if all(s["heard"] for s in scans) else "A house face was not heard, so that side draws nothing")
    c_all, c_drawn = sum(s["score"][1] for s in scans), sum(s["score"][3] for s in scans)
    c_found, c_wrong = sum(s["score"][0] * s["score"][1] for s in scans) / c_all, sum(s["score"][2] * s["score"][3] for s in scans) / max(c_drawn, .1)
    why = (f"{m(found):.1f} of {m(told):.1f} m of readable wall found; {m(wrong):.1f} of {m(drawn):.1f} m drawn is wrong. "
           f"The score table says {part(c_found)} found and {part(c_wrong)} wrong, because it lets either floor count and keeps the grey areas.")
    faulty = [s["side"] for s in scans if s["fault"]]
    under = (f'<p>{" and ".join(faulty).capitalize()} scan made with the simulator\'s gate fault; repeat pending.</p>' if faulty else "")
    crane_said = "; ".join(f"{s['side']}: {s['score'][0]:.2f} shown of {s['score'][1]:.1f} m, {s['score'][2]:.2f} wrong of {s['score'][3]:.1f} m" for s in scans)
    missing = [] if len({across(s["side"]) for s in scans}) == 2 else [
        "Walls running left to right" if not across(scans[0]["side"]) else "Walls running front to back"]
    pair = lambda fl, name: (f'<h3>{name}</h3><div class="pair"><figure><figcaption>What the radar shows</figcaption>{plan(scans, B[fl], walls, fl, W, D, True)}</figure>'
                             f'<figure><figcaption>The real house</figcaption>{plan(scans, B[fl], walls, fl, W, D, False)}</figure></div>')
    sections.append(
        f'<section><div class="head"><div><h1>{title}</h1><p><b>{stamp}.</b> The men stand 20 m outside the garden wall, about 22 m from the house. People, doors, furniture: can\'t be shown from here.</p>'
        + f'<p>{why}</p><p><b>An empty area can still have walls.</b> In a striped area only walls that run along the stripes can show.'
        + (f" {missing[0]} are not looked for from this side." if missing else "") + "</p>"
        + '<div class="key">' + key("right", "right") + key("wrong", "wrong") + key("missed", "missed") + key("grey", "can\'t tell") + "</div></div>"
        + site(scans, W, D, V.GAPS) + "</div>"
        + pair("ground", "Ground floor") + pair("up", "Upstairs") + under + "</section>")

html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clew: radar from 20 m beside the real house</title>
<style>
  body { margin: 0; padding: 12px; background: #fff; color: #111; font: 17px/1.4 "Times New Roman", "Liberation Serif", serif; }
  section { max-width: 1400px; margin: 0 auto 32px; }
  h1 { font-size: 21px; line-height: 1.25; font-weight: 600; margin: 0 0 6px; }
  h3 { font-size: 18px; font-weight: 600; margin: 16px 0 4px; }
  p { margin: 0 0 10px; max-width: 75em; }
  .key { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 10px 0 0; }
  .key span { display: flex; align-items: center; gap: 6px; }
  .sw { width: 44px; height: 20px; flex: none; }
  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 16px; }
  figure { margin: 0; }
  figcaption { font-weight: 600; }
  svg { display: block; width: 100%; height: auto; }
  svg text { font: 28px "Times New Roman", serif; fill: #111; }
  svg.site { width: 300px; max-width: 100%; flex: none; }
  svg text.tag { paint-order: stroke; stroke: #fff; stroke-width: 8px; }
  svg.site text { font-size: 34px; }
  .head { display: flex; gap: 24px; align-items: flex-start; justify-content: space-between; }
  @media (max-width: 700px) { .head { display: block; } svg.site { margin: 8px auto 0; } svg text { font-size: 36px; } .pair { grid-template-columns: 1fr; } }
  @media (min-width: 900px) { body { padding: 20px 28px; } h1 { font-size: 24px; } }
</style></head><body>
<svg width="0" height="0" style="position:absolute"><defs>
  <pattern id="flat" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#fff"/><line x1="0" y1="7" x2="14" y2="7" stroke="#b4b4b4" stroke-width="3"/></pattern>
  <pattern id="upright" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#fff"/><line x1="7" y1="0" x2="7" y2="14" stroke="#b4b4b4" stroke-width="3"/></pattern>
  <marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#111"/></marker>
  <marker id="head2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#111"/></marker>
</defs></svg>
""" + "\n".join(sections) + "\n</body></html>\n"
os.makedirs("docs/pictures", exist_ok=True)
out = os.path.abspath("docs/pictures/scan_vs_truth_20m.html")
open(out, "w").write(html)

# the same page as one picture, 1440 px wide, cut to its height
png = out[:-5] + ".png"
chrome = ["timeout", "60", "google-chrome", "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
          f"--user-data-dir={CACHE}/chr", "--virtual-time-budget=1500"]
subprocess.run(chrome + [f"--window-size=1440,{200 + 1500 * len(houses)}", f"--screenshot={png}", "file://" + out], capture_output=True, check=True)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im.crop((0, 0, im.width, min(im.height, box[3] + 20))).save(png, optimize=True)
print(out); print(png)
for h, s in houses.items():
    print(h, "|", "; ".join(f"{q['side']} {q['kind']}: Crane shown {q['score'][0]:.2f}, wrong {q['score'][2]:.2f}" for q in s))
