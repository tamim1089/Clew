"""Officer view beside the true house, drawn from one JSON file. Spec: docs/debate/agents/heron/officer_spec.md

Usage (repo root): slot.sh .venv/bin/python sim/figs/fig_officer_view.py data.json out_prefix
Writes out_prefix_page1_{390,1440}.png (the officer's page: one sentence and the plan) and out_prefix_page2_{390,1440}.png
(what was not searched, source, key; then, if the file has "truth", the score and radar beside the true house). 390 is drawn at 2x for a phone. It draws only what the file holds.

JSON, lengths in metres. x runs left to right as seen by the officer, y runs away from the officer (front wall y = 0).
{"status": "simulated" | "measured" | "TEST DATA",        required, printed on the picture
 "scanned_at": "03:10",                                    required
 "house": {"width": 15, "depth": 12},
 "officer": [x, y],                                        where the officer stands (y < 0 is in front)
 "stands": [[x, y], ...],                                  where the radar listened from, any of the four sides
 "walls_missing": "left to right" | "front to back" | "all" | "",   optional; else read from "parts" or the stands
 "not_looked": ["people upstairs", ...],                   printed under the headline
 "score": ["line", ...],                                   comparison page only; left out = "NOT SCORED"
 "age_min": 5, "shift_note": "text",                       optional
 "wall_rate": "9 of 10 drawn walls were real",             measured rate; without it no wall is drawn as sure
 "floors": {"ground": {...} , "upstairs": {...}},          a floor left out, or with "searched": false, is drawn NOT SEARCHED
 "truth":  {"ground": {...} , "upstairs": {...}}}          optional check panel; never part of the officer's screen
floor: {"searched": true, "walls_searched" | "doors_searched" | "boxes_searched" | "people_searched": false,
        "walls":  [{"from": [x, y], "to": [x, y], "sure": "sure" | "maybe"}],
        "doors":  [{"from": [x, y], "to": [x, y], "sure": "sure" | "maybe", "state": "open" | "shut" | "unknown"}],
        "boxes":  [{"x": x0, "y": y0, "w": w, "d": d, "sure": "sure" | "maybe", "name": "truth panel only"}],
        "people": [{"at": [x, y], "sure": "heard" | "maybe" (left out = maybe), "r": 1.0, "name": "truth panel only"}],
        "not_searched": [{"x": x0, "y": y0, "w": w, "d": d}]}
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

INK, PAPER, HATCH, RED = (17, 17, 17), (255, 255, 255), (125, 125, 125), (138, 0, 16)   # HATCH is 4.1 to 1 on white
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-{}.ttf"
FLOORS = [("ground", "GROUND FLOOR"), ("upstairs", "UPSTAIRS")]                          # ground first: where one goes in


def font(px, bold=False):
    return ImageFont.truetype(FONT.format("Bold" if bold else "Regular"), px)


def check(d):
    for k in ("status", "scanned_at", "house", "officer", "stands", "floors"):
        if k not in d:
            sys.exit(f"missing field: {k}")
    if d["status"] not in ("simulated", "measured", "TEST DATA"):
        sys.exit("status must be simulated, measured or TEST DATA")
    for part in ("floors", "truth"):
        for fl in d.get(part, {}).values():
            for p in fl.get("people", []):
                if p.get("sure", "maybe") not in ("heard", "maybe"):
                    sys.exit(f"person sure must be heard or maybe, got {p['sure']}")


def searched(d, key):
    fl = d["floors"].get(key)
    return bool(fl) and fl.get("searched", True)


def people_looked(d, key):
    return searched(d, key) and d["floors"][key].get("people_searched", True)


def walls_missing(d):
    """Which way the walls run that this scan could not see: "left to right", "front to back", "all" or "".
    Taken from "walls_missing", else from "parts", else from the sides the listening places are on."""
    if "walls_missing" in d:
        return d["walls_missing"]
    if "parts" in d:
        we, fb = (str(d["parts"].get(k, "")).startswith("searched") for k in ("walls west-east", "walls front-back"))
    else:
        wm = d["house"]["width"]
        we = any(q[0] < 0 or q[0] > wm for q in d["stands"])
        fb = any(0 <= q[0] <= wm for q in d["stands"])
    return "" if we and fb else "left to right" if we else "front to back" if fb else "all"


def screen_line(d):
    """The headline. Built from the data so it cannot say more than the picture."""
    done = [d["floors"][k] for k, _ in FLOORS if people_looked(d, k)]
    if done:
        heard = sum(p.get("sure") == "heard" for f in done for p in f.get("people", []))
        maybe = sum(p.get("sure", "maybe") == "maybe" for f in done for p in f.get("people", []))
        s = f"{heard} {'person' if heard == 1 else 'people'} heard" + (f", {maybe} maybe" if maybe else "") + ". There may be others anywhere."
        deaf = [n.lower() for k, n in FLOORS if searched(d, k) and not people_looked(d, k)]
        if deaf:
            s += f" People NOT searched for on the {' and '.join(deaf)}."
    else:
        s = "People NOT searched for. Anyone may be anywhere."
    miss = walls_missing(d)
    if miss:
        s += " NO walls searched." if miss == "all" else f" Walls running {miss} NOT searched."
    skipped = [n.capitalize() for k, n in FLOORS if not searched(d, k)]
    if skipped:
        s += f" {' and '.join(skipped)} NOT searched."
    part = [n.lower() for k, n in FLOORS if searched(d, k) and d["floors"][k].get("not_searched")]
    if part:
        s += f" Part of the {' and '.join(part)} not searched."
    return s


def not_looked(d):
    """What this scan did not look for: the file's own list, then anything its floor flags add."""
    out = list(d.get("not_looked", []))
    for flag, word in (("walls_searched", "walls"), ("doors_searched", "doors"), ("boxes_searched", "low furniture"), ("people_searched", "people")):
        on = [n.lower() for k, n in FLOORS if searched(d, k) and d["floors"][k].get(flag) is False]
        if on and not any(word.split()[-1] in x.lower() for x in out):
            out.append(f"{word} ({' and '.join(on)})")
    return "Not looked for in this scan: " + "; ".join(out) + "." if out else ""


def dashed(dr, a, b, width, fill, on, off):
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    t = 0.0
    while t < n:
        e = min(t + on, n)
        dr.line([(a[0] + ux * t, a[1] + uy * t), (a[0] + ux * e, a[1] + uy * e)], fill=fill, width=width)
        t += on + off


def hatched(w, h, step, width, cross=False, fill=HATCH, paper=PAPER):
    tile = Image.new("RGB", (w, h), paper)
    dr = ImageDraw.Draw(tile)
    for c in range(-h, w, step):
        dr.line([(c, h), (c + h, 0)], fill=fill, width=width)
        if cross:
            dr.line([(c, 0), (c + h, h)], fill=fill, width=width)
    return tile


def tag(dr, xy, text, f, pad, anchor="mm", ink=INK):
    box = dr.textbbox(xy, text, font=f, anchor=anchor)
    dr.rectangle([box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad], fill=PAPER)
    dr.text(xy, text, font=f, fill=ink, anchor=anchor)


def person(dr, c, rad, sure, u):
    if sure == "heard":                                      # solid disc with head and shoulders
        dr.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=RED, outline=PAPER, width=u)
        h = rad * .28
        dr.ellipse([c[0] - h, c[1] - rad * .65, c[0] + h, c[1] - rad * .65 + 2 * h], fill=PAPER)
        dr.pieslice([c[0] - rad * .55, c[1], c[0] + rad * .55, c[1] + rad * 1.05], 180, 360, fill=PAPER)
    else:                                                    # broken ring with a question mark
        dr.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=PAPER)
        for a in range(0, 360, 45):
            dr.arc([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], a, a + 27, fill=RED, width=3 * u)
        dr.text(c, "?", font=font(int(rad * 1.5), True), fill=RED, anchor="mm")


def place(dr, spots, text, f, house, taken, pad, ink=INK):
    """Put a word at the first spot where it lies inside the house and on no other word. No room: no word."""
    for xy, anchor in spots:
        x0, y0, x1, y1 = dr.textbbox(xy, text, font=f, anchor=anchor)
        box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
        if box[0] < house[0] + 2 or box[1] < house[1] + 2 or box[2] > house[2] - 2 or box[3] > house[3] - 2:
            continue
        if any(box[0] < t[2] and t[0] < box[2] and box[1] < t[3] and t[1] < box[3] for t in taken):
            continue
        dr.rectangle(box, fill=PAPER)
        dr.text(xy, text, font=f, fill=ink, anchor=anchor)
        taken.append(box)
        return True
    return False


def cant_tell(w, h, u):
    """Grey with lines: darker than the page, so it does not read as open floor."""
    return hatched(w, h, 16 * u, u, fill=(95, 95, 95), paper=(212, 212, 212))


def bounds(d):
    """Metres shown around the house: at least 1.3 m on all four sides, more if a listening place or the officer is further out."""
    wm, dm = d["house"]["width"], d["house"]["depth"]
    xs = [q[0] for q in d["stands"] + [d["officer"]]]
    ys = [q[1] for q in d["stands"] + [d["officer"]]]
    return (min(-1.3, min(xs) - .6), max(wm + 1.3, max(xs) + .6), min(-1.3, min(ys) - .7), max(dm + 1.3, max(ys) + .6))


def panel(d, key, truth, W, u):
    """One floor, W pixels wide. u is one screen pixel."""
    data = d.get("truth" if truth else "floors", {}).get(key)
    wm, dm = d["house"]["width"], d["house"]["depth"]
    left, right, low, high = bounds(d)
    s = W / (right - left)
    img = Image.new("RGB", (W, int((high - low) * s) + 24 * u), PAPER)
    dr = ImageDraw.Draw(img)

    def P(p):
        return ((p[0] - left) * s, (high - p[1]) * s)

    def rect(r):
        x0, y1 = P((r["x"], r["y"]))
        x1, y0 = P((r["x"] + r["w"], r["y"] + r["d"]))
        return [int(x0), int(y0), int(x1), int(y1)]

    house = [int(v) for v in (*P((0, dm)), *P((wm, 0)))]
    size = (house[2] - house[0], house[3] - house[1])
    f, fb = font(14 * u), font(16 * u, True)
    skip = not truth and not searched(d, key)
    if skip:
        img.paste(hatched(*size, 9 * u, 2 * u, cross=True), house[:2])
    elif not truth:                                          # every searched spot starts as can't tell
        img.paste(cant_tell(*size, u), house[:2])
    data = {} if (skip or data is None) else data
    strips = [rect(r) for r in data.get("not_searched", [])]
    for x0, y0, x1, y1 in strips:
        img.paste(hatched(x1 - x0, y1 - y0, 9 * u, 2 * u, cross=True), (x0, y0))
    sure_ok = truth or bool(d.get("wall_rate"))
    for b in data.get("boxes", []):
        box = rect(b)
        dr.rectangle(box, fill=PAPER)
        if truth or b.get("sure") == "sure":
            dr.rectangle(box, outline=INK, width=2 * u)
        else:
            x0, y0, x1, y1 = box
            for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                dashed(dr, a, c, 2 * u, INK, 4 * u, 4 * u)
        word = b.get("name", "thing") if truth else "thing"
        if dr.textlength(word, font=f) < box[2] - box[0] - 4 * u and box[3] - box[1] > 18 * u:
            dr.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), word, font=f, fill=INK, anchor="mm")

    def maybe_wall(a, b):
        dr.line([a, b], fill=PAPER, width=9 * u)
        dashed(dr, a, b, 5 * u, INK, 10 * u, 6 * u)

    for w in data.get("walls", []):
        a, b = P(w["from"]), P(w["to"])
        if sure_ok and (truth or w.get("sure") == "sure"):
            dr.line([a, b], fill=INK, width=6 * u)
        else:
            maybe_wall(a, b)
    doors, marks = [], []
    for o in data.get("doors", []):
        a, b = P(o["from"]), P(o["to"])
        n = max(math.dist(a, b), 1)
        ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not truth and o.get("sure") != "sure":            # an unsure door is never an opening: dashed wall with a "?" in it
            e = .3 * s
            maybe_wall((a[0] - ux * e, a[1] - uy * e), (b[0] + ux * e, b[1] + uy * e))
            marks.append(mid)
            continue
        dr.line([a, b], fill=PAPER, width=10 * u)
        for p in (a, b):                                     # the two door posts
            dr.line([(p[0] - uy * 8 * u, p[1] + ux * 8 * u), (p[0] + uy * 8 * u, p[1] - ux * 8 * u)], fill=INK, width=3 * u)
        state = o.get("state", "unknown")
        if state == "shut":
            dr.line([a, b], fill=INK, width=2 * u)
        elif state == "open":                                # leaf swung 45 degrees
            c, sn = math.cos(math.pi / 4), math.sin(math.pi / 4)
            dr.line([a, (a[0] + (ux * c - uy * sn) * n, a[1] + (ux * sn + uy * c) * n)], fill=INK, width=2 * u)
        doors.append((*mid, abs(ux) > abs(uy), "door" + ("" if state == "unknown" else " " + state)))
    r = 10 * u                                               # "?" marks go on top, pulled inside the house
    marks = [(min(max(x, house[0] + r + 3 * u), house[2] - r - 3 * u), min(max(y, house[1] + r + 3 * u), house[3] - r - 3 * u)) for x, y in marks]
    for mid in marks:
        dr.ellipse([mid[0] - r, mid[1] - r, mid[0] + r, mid[1] + r], fill=PAPER, outline=INK, width=u)
        dr.text(mid, "?", font=fb, fill=INK, anchor="mm")
    dr.rectangle(house, outline=INK, width=6 * u if truth else 2 * u)     # the radar is given the outline, so it is thin
    taken, rad = [], 13 * u
    people = data.get("people", []) if (truth or people_looked(d, key)) else []
    for mid in marks:
        taken.append((mid[0] - 11 * u, mid[1] - 11 * u, mid[0] + 11 * u, mid[1] + 11 * u))
    for p in people:
        c = P(p["at"])
        taken.append((c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad))
    for p in people:
        c = P(p["at"])
        sure = "heard" if truth else p.get("sure", "maybe")
        if not truth and p.get("r"):
            r = p["r"] * s
            dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=RED, width=u)
        person(dr, c, rad, sure, u)
        word = p.get("name", "person") if truth else ("PERSON" if sure == "heard" else "maybe")
        near = [((c[0], c[1] + rad + 11 * u), "mm"), ((c[0], c[1] - rad - 11 * u), "mm"), ((c[0] + rad + 5 * u, c[1]), "lm"), ((c[0] - rad - 5 * u, c[1]), "rm")]
        place(dr, near, word, fb, house, taken, 2 * u, ink=RED)
    for x, y, level, word in doors:
        if level:
            spots = [((x, y - 18 * u), "mm"), ((x, y + 18 * u), "mm")]
        else:
            spots = [((x + 13 * u, y), "lm"), ((x - 13 * u, y), "rm")]
            if word.endswith("open"):
                spots = spots[::-1]
        place(dr, spots, word, f, house, taken, u)
    for x0, y0, x1, y1 in strips:                            # the word only if the strip is tall and wide enough
        if y1 - y0 >= 22 * u and x1 - x0 >= dr.textlength("not searched", font=f) + 10 * u:
            place(dr, [(((x0 + x1) / 2, (y0 + y1) / 2), "mm")], "not searched", f, house, taken, 3 * u)
    if skip:
        place(dr, [(((house[0] + house[2]) / 2, (house[1] + house[3]) / 2), "mm")], "NOT SEARCHED", font(26 * u, True), house, taken, 8 * u)
    elif not truth:                                          # say what the grey means on the picture itself
        lines = [(min(a[0], b[0]) - 5 * u, min(a[1], b[1]) - 5 * u, max(a[0], b[0]) + 5 * u, max(a[1], b[1]) + 5 * u)
                 for a, b in ((P(w["from"]), P(w["to"])) for w in data.get("walls", []))] + [tuple(rect(b)) for b in data.get("boxes", [])]
        cx, spots = (house[0] + house[2]) / 2, []
        for part in (.5, .25, .72, .12, .88, .38, .62):
            y = house[1] + size[1] * part
            spots += [((cx, y), "mm"), ((house[0] + size[0] * .27, y), "mm"), ((house[0] + size[0] * .7, y), "mm")]
        busy = taken + lines                                 # the big words stay off walls, things and marks
        miss = walls_missing(d)
        said = ["grey: can't tell"]
        if miss:
            said.append("no walls looked for" if miss == "all" else f"{miss.replace(' to ', '-')} walls NOT looked for")
        for text in said:
            place(dr, spots, text, fb, house, busy, 4 * u) or place(dr, spots, text, fb, house, taken, 4 * u)
    if key == "ground":
        t = 7 * u
        for q in d["stands"]:
            x, y = P(q)
            dx, dy = (1, 0) if q[0] < 0 else (-1, 0) if q[0] > wm else (0, -1) if q[1] < 0 else (0, 1)   # points at the house
            dr.polygon([(x + dx * t, y + dy * t), (x - dx * t + dy * t, y - dy * t + dx * t), (x - dx * t - dy * t, y - dy * t - dx * t)], fill=INK)
        ox, oy = P(d["officer"])
        dr.rectangle([ox - 7 * u, oy - 7 * u, ox + 7 * u, oy + 7 * u], outline=INK, width=3 * u)
        right_of = ox < W * .7
        dr.text((ox + (13 * u if right_of else -13 * u), oy), "YOU", font=fb, fill=INK, anchor="lm" if right_of else "rm")
    y = img.height - 18 * u                                  # 5 m scale under every plan
    x1 = house[2]
    x0 = x1 - 5 * s
    dr.line([(x0, y), (x1, y)], fill=INK, width=2 * u)
    for x in (x0, x1):
        dr.line([(x, y - 5 * u), (x, y + 5 * u)], fill=INK, width=2 * u)
    dr.text((x0 - 8 * u, y), "5 m", font=f, fill=INK, anchor="rm")
    return img


def wrap(dr, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if dr.textlength(t, font=f) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


def words(W, u, text, px, bold=False, pad=6):
    f = font(px * u, bold)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = wrap(probe, text, f, W - 24 * u)
    lh = int(px * 1.22 * u)
    img = Image.new("RGB", (W, lh * len(lines) + 2 * pad * u), PAPER)
    dr = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        dr.text((12 * u, pad * u + i * lh), line, font=f, fill=INK)
    return img


def key_block(d, W, u, cols):
    """Symbols drawn with the same code as the plans."""
    items = ["heard", "maybe", "wall", "wallm", "door", "box", "tell", "skip", "stand"]
    text = {"heard": "person heard (ring: may be this far off)", "maybe": "maybe a person",
            "wall": f"wall ({d['wall_rate']})" if d.get("wall_rate") else "wall (not used: no measured rate)",
            "wallm": "maybe a wall", "door": "gap in a wall: door", "doorm": "maybe a door: treat as wall", "box": "a thing; what it is, unknown",
            "tell": "can't tell: someone may be here", "skip": "not searched", "stand": "where the radar listened"}
    if not d.get("wall_rate"):
        items.remove("wall")
    if not any(people_looked(d, k) for k, _ in FLOORS):      # a person sign here would read as "none seen, so nobody"
        items = [k for k in items if k not in ("heard", "maybe")]
    fl = [f for f in d["floors"].values() if f]
    if any(o.get("sure") != "sure" for f in fl for o in f.get("doors", [])):
        items.insert(items.index("door"), "doorm")
    if not any(o.get("sure") == "sure" for f in fl for o in f.get("doors", [])):
        items.remove("door")
    cw, rh = W // cols, 30 * u
    img = Image.new("RGB", (W, rh * math.ceil(len(items) / cols) + 8 * u), PAPER)
    dr = ImageDraw.Draw(img)
    for i, k in enumerate(items):
        x, y = 12 * u + (i % cols) * cw, 4 * u + (i // cols) * rh
        a, b, m = x, x + 34 * u, y + rh // 2
        if k in ("heard", "maybe"):
            person(dr, (x + 17 * u, m), 11 * u, k, u)
        elif k == "wall":
            dr.line([(a, m), (b, m)], fill=INK, width=6 * u)
        elif k == "wallm":
            dashed(dr, (a, m), (b, m), 4 * u, INK, 9 * u, 6 * u)
        elif k == "door":
            for p in ((a, a + 8 * u), (b - 8 * u, b)):
                dr.line([(p[0], m), (p[1], m)], fill=INK, width=4 * u)
            for p in (a + 8 * u, b - 8 * u):
                dr.line([(p, m - 8 * u), (p, m + 8 * u)], fill=INK, width=3 * u)
        elif k == "doorm":
            dashed(dr, (a, m), (b, m), 4 * u, INK, 9 * u, 6 * u)
            dr.ellipse([x + 8 * u, m - 9 * u, x + 26 * u, m + 9 * u], fill=PAPER, outline=INK, width=u)
            dr.text((x + 17 * u, m), "?", font=font(14 * u, True), fill=INK, anchor="mm")
        elif k == "box":
            dr.rectangle([a, m - 10 * u, b, m + 10 * u], outline=INK, width=2 * u)
        elif k in ("tell", "skip"):
            tile = hatched(34 * u, 22 * u, 9 * u, 2 * u, cross=True) if k == "skip" else cant_tell(34 * u, 22 * u, u)
            img.paste(tile, (a, m - 11 * u))
            dr.rectangle([a, m - 11 * u, b, m + 11 * u], outline=INK, width=u)
        else:
            dr.polygon([(x + 17 * u, m - 8 * u), (x + 11 * u, m + 4 * u), (x + 23 * u, m + 4 * u)], fill=INK)
        dr.text((x + 42 * u, m), text[k], font=font(14 * u), fill=INK, anchor="lm")
    return img


def stack(parts, W):
    img = Image.new("RGB", (W, sum(p.height for p in parts)), PAPER)
    y = 0
    for p in parts:
        img.paste(p, (0, y))
        y += p.height
    return img


def floor(d, key, name, truth, W, u, below=False):
    parts = [words(W, u, name, 17, True, pad=3), panel(d, key, truth, W, u)]
    return stack(parts[::-1] if below else parts, W)      # page 1: nothing but the sentence stands above the plan


def beside(parts):
    img = Image.new("RGB", (sum(p.width for p in parts), max(p.height for p in parts)), PAPER)
    x = 0
    for p in parts:
        img.paste(p, (x, 0))
        x += p.width
    return img


def banner(d, width, u, two):
    if d["status"] != "TEST DATA":
        return []
    band = words(width, u, "TEST DATA. MADE UP. NOT A RADAR RESULT.", 30 if two else 22, True, pad=8)
    ImageDraw.Draw(band).rectangle([2 * u, 2 * u, width - 2 * u, band.height - 2 * u], outline=INK, width=4 * u)
    return [band]


def age(d):
    """A still picture cannot count minutes, so it shows the clock time, or the age if the file gives one."""
    if "age_min" in d:
        return f"Scan is {d['age_min']} min old"
    return f"Scanned {d['scanned_at'].split(' (')[0]}"


def one_line(d):
    """Page 1's only sentence. The plan says the rest."""
    done = [d["floors"][k] for k, _ in FLOORS if people_looked(d, k)]
    if done:
        heard = sum(p.get("sure") == "heard" for f in done for p in f.get("people", []))
        maybe = sum(p.get("sure", "maybe") == "maybe" for f in done for p in f.get("people", []))
        line = f"{heard} heard" + (f", {maybe} maybe" if maybe else "") + ". Others may be anywhere."
    else:
        line = "Anyone may be inside: people not listened for."
    if any(d["floors"][k].get("walls") for k, _ in FLOORS if searched(d, k)):
        line += " A wall line can hide a door."
    return line


def not_searched_band(d, name, width, u):
    """A floor nobody searched takes one strip, not a whole plan."""
    img = Image.new("RGB", (width, 70 * u), PAPER)
    img.paste(hatched(width - 24 * u, 62 * u, 9 * u, 2 * u, cross=True), (12 * u, 4 * u))
    place(ImageDraw.Draw(img), [((width / 2, 35 * u), "mm")], f"{name} NOT SEARCHED", font(22 * u, True), [0, 0, width, 70 * u], [], 8 * u)
    return img


def officer_page(d, width, u, two):
    """Page 1, the officer's: one sentence and the plan."""
    parts = banner(d, width, u, two) + [words(width, u, one_line(d), 26 if two else 21, True, pad=8)]
    note = f"{age(d)}, {d['status']}."
    done = [(k, n) for k, n in FLOORS if searched(d, k)]
    each = width // 2 if two and len(done) == 2 else min(width, 900 * u)
    plans = [floor(d, k, f"{n}. {note}", False, each, u, below=True) for k, n in done]
    if len(plans) == 2 and two:
        parts.append(beside(plans))
    else:
        for plan in plans:                                   # one floor alone sits in the middle
            full = Image.new("RGB", (width, plan.height), PAPER)
            full.paste(plan, ((width - plan.width) // 2, 0))
            parts.append(full)
    parts += [not_searched_band(d, n, width, u) for k, n in FLOORS if not searched(d, k)]
    return stack(parts, width)


def check_page(d, width, u, two):
    """Page 2: everything page 1 left out (what was not searched, source, key), then our check against the truth."""
    parts = banner(d, width, u, two) + [words(width, u, screen_line(d), 22 if two else 19, True, pad=8)]
    if not_looked(d):
        parts.append(words(width, u, not_looked(d), 17, False, pad=3))
    note = f"{age(d)}. People move. Source: {d['status']}. {d['scanned_at'].partition(' (')[2].rstrip(')')}. {d.get('shift_note', '')} Your side is at the bottom."
    parts.append(words(width, u, note.replace(" . ", " "), 15, pad=3))
    parts.append(key_block(d, width, u, 4 if two else 1))
    if not d.get("truth"):
        return stack(parts, width)
    parts.append(words(width, u, "OUR CHECK, NOT THE OFFICER'S SCREEN. Radar beside the true house.", 20, True, pad=14))
    for line in d.get("score") or ["NOT SCORED. Looking alike here proves nothing."]:
        parts.append(words(width, u, line, 17, True, pad=3))
    for k, n in FLOORS:
        pair = [floor(d, k, f"{n}: radar", False, width // 2 if two else width, u), floor(d, k, f"{n}: true house", True, width // 2 if two else width, u)]
        parts += [beside(pair)] if two else pair
    return stack(parts, width)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    data = json.load(open(sys.argv[1]))
    check(data)
    for name, (w, u, two) in {"390": (780, 2, False), "1440": (1440, 1, True)}.items():
        for page, make in (("page1", officer_page), ("page2", check_page)):
            out = f"{sys.argv[2]}_{page}_{name}.png"
            img = make(data, w, u, two)
            img.save(out)
            print(out, img.size)
    for truth, tag_name in ((False, "radar"), (True, "true")):            # bare ground plans for web pages
        if not truth or data.get("truth"):
            panel(data, "ground", truth, 780, 2).save(f"{sys.argv[2]}_plan_ground_{tag_name}.png")
    print(one_line(data))
