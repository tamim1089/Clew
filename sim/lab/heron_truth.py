"""Radar lines beside the truth: right, wrong and missed walls, told apart by shape as well as colour. Simulated.
    python sim/lab/heron_truth.py G503 [G505 ...]
Radar lines come from docs/debate/agents/lynx/assemble/view_<house>.json, true walls and doorways from crane_controls.plan
(not from the view file). Inner walls only, ground floor. A drawn piece is right within 0.3 m of a true wall running the
same way (claude_wall_split's distance). This is for the eye, not a frozen score.
Writes docs/debate/agents/heron/check_<house>_{390,1440}.png."""
import sys, json
sys.path[:0] = ["sim", "sim/lab", "sim/figs"]
import numpy as np
from PIL import Image, ImageDraw
import crane_controls as C
import fig_officer_view as G

STEP, NEAR = 0.1, 0.3


def pieces(d):
    """Drawn lines as (axis, at, from, to). Axis "x" runs left to right."""
    for w in d["floors"]["ground"]["walls"]:
        (x0, y0), (x1, y1) = w["from"], w["to"]
        yield ("x", y0, min(x0, x1), max(x0, x1)) if abs(y1 - y0) < abs(x1 - x0) else ("y", x0, min(y0, y1), max(y0, y1))


def judge(drawn, plan):
    """Cut drawn lines and true walls into 0.1 m bits and sort them: right, wrong, missed."""
    right, wrong, missed, across = [], [], [], 0
    for ax, at, a, b in drawn:
        for u in np.arange(a + STEP / 2, b, STEP):
            near = [w for w in plan if w["axis"] == ax and abs(w["at"] - at) <= NEAR and w["a"] - .05 < u < w["b"] + .05]
            door = [any(p < u < q for p, q in w["doors"]) for w in near]
            (right if near and not all(door) else wrong).append((ax, at, u))
            across += bool(near) and all(door)
    for w in plan:
        for u in np.arange(w["a"] + STEP / 2, w["b"], STEP):
            if any(p < u < q for p, q in w["doors"]):
                continue
            if not any(ax == w["axis"] and abs(at - w["at"]) <= NEAR and a - .05 < u < b + .05 for ax, at, a, b in drawn):
                missed.append((w["axis"], w["at"], u))
    return right, wrong, missed, across * STEP


def house(d, W, u):
    """An empty outline, same scale and direction for both halves: your side at the bottom."""
    w, h = d["house"]["width"], d["house"]["depth"]
    s = (W - 24 * u) / w
    img = Image.new("RGB", (W, int(h * s) + 56 * u), G.PAPER)
    dr = ImageDraw.Draw(img)
    P = lambda x, y: (12 * u + x * s, 6 * u + (h - y) * s)
    dr.rectangle([*P(0, h), *P(w, 0)], outline=G.INK, width=u)
    cx, by = P(w / 2, 0)
    dr.rectangle([cx - 30 * u, by + 14 * u, cx - 18 * u, by + 26 * u], outline=G.INK, width=2 * u)
    dr.text((cx - 10 * u, by + 20 * u), "YOU", fill=G.INK, font=G.font(17 * u, True), anchor="lm")
    return img, dr, P, s


def seg(P, ax, at, a, b):
    return (P(a, at), P(b, at)) if ax == "x" else (P(at, a), P(at, b))


def bit(dr, P, kind, ax, at, um, u, i):
    """One 0.1 m bit. Right: solid bar. Wrong: red crosses. Missed: hollow bar."""
    (x0, y0), (x1, y1) = seg(P, ax, at, um - STEP / 2, um + STEP / 2)
    x, y, r = (x0 + x1) / 2, (y0 + y1) / 2, 4 * u
    if kind == "right":
        dr.line([(x0, y0), (x1, y1)], fill=G.INK, width=8 * u)
    elif kind == "unsearched":
        if i % 3 == 0:
            dr.ellipse([x - 2 * u, y - 2 * u, x + 2 * u, y + 2 * u], fill=G.INK)
    elif kind == "missed":
        for o in (-r, r):
            off = (0, o) if ax == "x" else (o, 0)
            dr.line([(x0 + off[0], y0 + off[1]), (x1 + off[0], y1 + off[1])], fill=G.INK, width=u)
    elif i % 4 == 0:
        dr.line([(x - r, y - r), (x + r, y + r)], fill=G.RED, width=2 * u)
        dr.line([(x - r, y + r), (x + r, y - r)], fill=G.RED, width=2 * u)


def sign(W, u, kind, text):
    img = Image.new("RGB", (W, 26 * u), G.PAPER)
    dr = ImageDraw.Draw(img)
    P = lambda x, y: (12 * u + x * 30 * u, 13 * u)
    for i, x in enumerate(np.arange(STEP / 2, 1.2, STEP)):
        bit(dr, P, kind, "x", 0, x, u, i)
    dr.text((58 * u, 13 * u), text, fill=G.INK, font=G.font(17 * u), anchor="lm")
    return img


def draw(name, d, W, u, two):
    drawn, plan = list(pieces(d)), C.plan(name)
    right, wrong, missed, across = judge(drawn, plan)
    # walls you could only see from stands nobody used are "not looked for", which is not the same as missed
    blind = {ax for ax, part in (("x", "walls front-back"), ("y", "walls west-east")) if d["parts"][part].startswith("not")}
    unsearched = [b for b in missed if b[0] in blind]
    missed = [b for b in missed if b[0] not in blind]
    left, dr, P, _ = house(d, W, u)
    for ax, at, a, b in drawn:
        p, q = seg(P, ax, at, a, b)
        G.dashed(dr, p, q, 4 * u, G.INK, 8 * u, 5 * u)
    check, dr, P, _ = house(d, W, u)
    for w in plan:                                          # door posts, so a cross in a doorway is seen as one
        for p, q in w["doors"]:
            for t in (p, q):
                x, y = seg(P, w["axis"], w["at"], t, t)[0]
                dr.line([(x, y - 7 * u), (x, y + 7 * u)] if w["axis"] == "x" else [(x - 7 * u, y), (x + 7 * u, y)], fill=G.INK, width=u)
    for kind, bits in (("unsearched", unsearched), ("missed", missed), ("right", right), ("wrong", wrong)):
        for i, (ax, at, um) in enumerate(bits):
            bit(dr, P, kind, ax, at, um, u, i)
    n = lambda bits: f"{len(bits) * STEP:.0f} m"
    halves = [G.stack([G.words(W, u, "What the radar drew", 18, True, pad=4), left], W),
              G.stack([G.words(W, u, "Checked against the true house", 18, True, pad=4), check,
                       sign(W, u, "right", f"drawn and right: {n(right)}"),
                       sign(W, u, "wrong", f"drawn and wrong: {n(wrong)} (doorways: {across:.0f} m)"),
                       sign(W, u, "missed", f"real wall, not drawn: {n(missed)}")]
                      + ([sign(W, u, "unsearched", f"real wall, not looked for: {n(unsearched)}")] if unsearched else []), W)]
    img = G.beside(halves) if two else G.stack(halves, W)
    kind = "a practice house, the wall rule was set on it" if "PRACTICE" in d["scanned_at"] else "a new house, nothing was set on it"
    note = f"Simulated house {name}: {kind}. Ground floor, inner walls only."
    return G.stack([img, G.words(img.width, u, note, 15, pad=6)], img.width), (right, wrong, missed, across, drawn, plan)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = json.load(open(f"docs/debate/agents/lynx/assemble/view_{name}.json"))
        for size, (W, u, two) in {"390": (780, 2, False), "1440": (720, 1, True)}.items():
            img, (r, w, m, ac, drawn, plan) = draw(name, d, W, u, two)
            img.save(f"docs/debate/agents/heron/check_{name}_{size}.png")
        for ax, label in (("y", "front-back"), ("x", "left-right")):
            c = lambda bits: sum(b[0] == ax for b in bits) * STEP
            print(f"{name} {label}: right {c(r):.1f} wrong {c(w):.1f} missed {c(m):.1f} m")
        print(f"{name} across doorways {ac:.1f} m")
