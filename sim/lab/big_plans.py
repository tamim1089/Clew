"""Three large real villas copied as plans of the ground floor, for one question: is the generator villa_wide.py too dense? Read by eye on a 1 m grid laid over the drawing (about 0.1 m). No radar, no furniture, not used for tuning.
inner: (axis, at, from, to, doors and openings), house on both sides. step: walls and glass fronts of the stepped outline that lie more than 1 m inside the rectangle; "straightened" leaves them out, the last column counts them as standing in front. floor: real ground floor area without the notches, m2 (by hand from the same grid).
Usage: python big_plans.py -> table and results/oneside/big_plans.txt;  python big_plans.py over <folder with the grid pictures g_*.png> <out.png> -> walls laid over the drawings"""
import sys; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
P = {
 "Jubail V5 Executive": dict(pic="jv5e", org=(28, 1165), box=(.3, 17.2, .2, 15.9), floor=230, link="https://jubailisland.ae/wp-content/uploads/2022/06/Villa-Type-V5-Executive-V2.pdf", inner=[
  ("y", 6.65, 9.5, 14.6, []), ("x", 9.65, 10.05, 10.75, []), ("y", 5.05, 3.15, 8.05, []), ("y", 6.7, 4.6, 8.1, []), ("y", 10.6, 4.6, 8.1, []), ("y", 2.95, .4, 3.15, [(.6, 1.5)]), ("y", 1.25, 6.8, 8.05, []), ("y", 12.9, 4.7, 9.7, [(8.65, 9.35), (6.0, 6.85)]), ("y", 15.25, 7.75, 9.6, [(8.65, 9.35)]), ("y", 14.7, 5.15, 7.7, [(6.2, 6.85)]),
  ("x", 9.65, 12.9, 17.1, []), ("x", 8.05, .4, 6.7, [(1.5, 2.4), (5.1, 5.9)]), ("x", 6.8, .4, 1.3, []), ("x", 6.6, 5.05, 6.7, [(5.1, 5.9)]), ("x", 5.2, 5.05, 6.7, []), ("x", 3.15, 2.35, 6.7, [(5.7, 6.4)]), ("x", 7.7, 12.9, 17.1, []), ("x", 5.15, 14.7, 17.1, [])],
  step=[("y", 6.65, .2, 4.6), ("y", 12.9, 1.1, 4.7), ("y", 6.65, 14.6, 15.9), ("y", 10.6, 14.6, 15.9), ("x", 4.75, 6.65, 12.9), ("x", 14.6, 6.65, 10.6)]),
 "Jubail V6 Select": dict(pic="jv6s", org=(38, 1620), box=(.15, 20.6, .1, 21.1), floor=337, link="https://jubailisland.ae/wp-content/uploads/2022/05/6073fc5e72cc4307008bf793_Type-V6-Select-1.pdf", inner=[
  ("x", 13.6, 1.65, 5.95, [(2.3, 3.2)]), ("x", 13.6, 7.15, 8.75, []), ("x", 13.6, 9.95, 15.4, []), ("x", 11.85, 1.35, 2.45, []), ("x", 10.5, 1.35, 4.2, [(2.5, 3.4)]), ("x", 11.45, 4.2, 5.9, [(4.9, 5.6)]), ("x", 9.9, 3.6, 5.9, []), ("x", 8.3, 3.6, 5.9, []), ("x", 6.25, .3, 5.9, []), ("x", 4.4, .4, 4.05, []), ("x", 4.4, 5.25, 5.9, []),
  ("x", 6.15, 9.95, 15.4, [(10.65, 12.15)]), ("x", 4.55, 9.95, 12.15, [(11.15, 11.9)]), ("x", 2.3, 9.95, 12.1, [(11.15, 11.9)]), ("y", 5.8, 13.6, 14.3, []), ("y", 2.35, 10.5, 11.9, []), ("y", 4.2, 9.9, 13.6, []), ("y", 5.85, 2.7, 13.4, [(12.4, 13.4), (6.45, 7.2), (4.65, 5.6)]), ("y", 3.6, 6.25, 9.9, [(8.95, 9.7)]), ("y", 4.0, 4.4, 6.25, [(4.55, 5.3)]),
  ("y", 10.1, 7.4, 12.3, []), ("y", 10.1, 2.6, 4.6, []), ("y", 10.4, .4, 2.2, []), ("y", 12.1, .1, 4.6, [])],
  step=[("y", 15.25, 6.25, 13.5), ("x", 13.6, 15.4, 17.4), ("y", 17.25, 13.5, 19.3), ("x", 19.1, 5.95, 17.4), ("y", 5.8, 19.1, 21.1), ("y", 5.85, .1, 2.7), ("y", 10.1, .1, 2.6), ("x", 2.75, 5.95, 9.95), ("x", 6.15, 15.4, 20.6), ("y", 1.45, 10.6, 13.6)]),
 "Jubail V6 Elite": dict(pic="jv6e", org=(38, 1376), box=(.2, 28.3, .1, 18.85), floor=381, link="https://jubailisland.ae/wp-content/uploads/2022/05/6073fc5ebfba5c2e23426e31_Type-V6-Elite-1.pdf", inner=[
  ("y", 6.7, 3.95, 17.1, [(11.7, 12.9), (10.05, 11.2), (7.9, 9.5), (4.95, 5.9)]), ("x", 11.6, .35, 6.85, [(1.5, 2.45)]), ("x", 10.3, .35, 1.35, []), ("y", 1.25, 10.2, 11.6, []), ("y", 5.05, 6.0, 11.6, []), ("x", 9.7, 5.0, 6.7, []), ("x", 7.75, 5.1, 6.7, [(5.8, 6.55)]), ("x", 6.1, 5.1, 6.7, []), ("y", 13.15, 6.0, 17.1, [(10.5, 11.7)]), ("x", 11.75, 13.3, 19.3, [(13.4, 14.35)]),
  ("y", 19.15, 11.7, 12.2, []), ("x", 10.45, 13.0, 19.3, [(13.4, 14.35), (16.85, 18.75)]), ("y", 14.95, 2.1, 10.45, []), ("y", 16.8, 8.55, 10.45, [(9.5, 10.25)]), ("y", 18.8, 8.55, 10.45, []), ("x", 8.55, 14.95, 19.3, []), ("y", 17.35, 6.65, 8.5, [(6.85, 7.6)]), ("x", 6.65, 14.95, 17.4, []), ("y", 19.25, 6.65, 8.55, [(6.8, 7.75)]), ("x", 6.1, 13.0, 15.0, [(13.45, 14.2)]),
  ("x", 4.8, 8.65, 15.0, [(9.5, 10.25), (13.5, 14.2)]), ("y", 9.25, 3.0, 4.8, []), ("y", 12.6, .4, 4.7, [(.55, 1.3)]), ("x", 2.05, 12.6, 15.0, []), ("y", 21.9, 6.65, 13.7, [(10.5, 11.7)])],
  step=[("y", 6.7, .1, 3.95), ("y", 6.7, 17.1, 17.95), ("x", 4.1, .35, 6.85), ("x", 3.0, 6.85, 9.1), ("y", 9.2, .1, 3.0), ("y", 14.95, .1, 2.1), ("y", 19.25, 2.1, 6.65), ("x", 6.65, 19.3, 21.75), ("y", 21.9, 5.8, 6.65), ("y", 21.9, 13.7, 15.3), ("x", 13.7, 19.3, 21.75), ("y", 19.15, 13.7, 18.85), ("y", 13.15, 17.1, 18.85), ("x", 17.05, 6.85, 13.1), ("x", 6.05, 21.9, 28.3), ("x", 15.0, 21.9, 28.3), ("x", 2.3, 15.0, 19.3)])}
CHECK = {      # read only after ROOMS=grow in villa_wide.py was fixed; other developer (Modon). Al Naseem 5 bed left out: same ground floor as 4 bed. Slanted side walls of Heights 01 straightened
 "Nawayef Heights 01": dict(pic="n01", org=(31.7, 1573), px=64, box=(.5, 25.5, .4, 23.7), floor=491, link="https://world.modon.com/abu-dhabi/hudayriyat/pdf/Nawayef%20East/Heights%20East%20Type%201%20Digital.pdf", inner=[
  ("y", 9.3, 15.9, 23.7, []), ("y", 6.0, 9.2, 14.0, [(11.4, 12.5)]), ("y", 8.15, 10.0, 13.9, []), ("y", 11.6, 3.5, 14.0, [(8.6, 9.8)]), ("x", 11.8, 8.15, 11.5, [(8.35, 9.2)]), ("y", 7.7, 5.6, 8.4, []), ("y", 10.9, 6.7, 8.4, []), ("y", 14.35, 12.8, 13.9, []), ("y", 14.35, 8.2, 8.9, []), ("y", 19.05, 8.3, 13.9, []), ("y", 19.85, 8.3, 13.9, [(11.1, 13.5)]),
  ("y", 14.5, 3.5, 6.9, []), ("y", 16.4, 5.0, 6.8, [(5.6, 6.5)]), ("y", 19.3, 5.0, 6.9, []), ("y", 19.85, .4, 3.4, []), ("y", 21.55, 4.6, 5.3, []), ("y", 21.8, 14.4, 16.9, []), ("y", 21.8, 6.6, 8.8, [(7.1, 8.1)]), ("x", 13.9, 1.0, 6.3, []), ("x", 13.9, 7.5, 11.6, []), ("x", 13.9, 14.2, 19.9, []), ("x", 10.0, 7.65, 11.5, [(8.4, 9.2)]),
  ("x", 8.35, 7.7, 11.6, [(9.7, 10.7)]), ("x", 7.75, 10.9, 11.6, []), ("x", 6.7, 10.9, 11.6, []), ("x", 5.55, 7.65, 11.6, []), ("x", 8.3, 19.0, 19.9, []), ("x", 10.7, 19.1, 19.9, []), ("x", 6.8, 14.5, 19.9, [(18.1, 19.0)]), ("x", 5.0, 14.5, 20.35, []), ("x", 5.25, 21.5, 24.4, []), ("x", 2.75, 19.9, 24.4, [(21.9, 23.1)]), ("x", 16.85, 21.8, 25.2, [(23.1, 24.1)]),
  ("x", 14.4, 21.8, 25.0, []), ("x", 14.9, 21.8, 23.2, []), ("x", 8.75, 21.8, 24.4, []), ("x", 6.65, 21.8, 24.4, []), ("x", 22.45, 24.6, 25.4, []), ("x", 18.35, 24.6, 25.3, [])],
  step=[("y", 6.0, 2.1, 9.2), ("x", 9.3, 1.3, 6.0), ("x", 2.1, 6.0, 11.6), ("y", 11.6, 2.1, 3.5), ("x", 3.6, 11.6, 14.5), ("y", 14.5, .4, 3.5), ("y", 24.4, .4, 14.4)]),
 "Nawayef Heights 05": dict(pic="n05", org=(26.9, 1328), px=64, box=(.4, 22.2, .3, 19.0), floor=316, link="https://world.modon.com/abu-dhabi/hudayriyat/pdf/Nawayef%20East/Heights%20East%20Type%205%20Digital.pdf", inner=[
  ("y", 14.4, 12.7, 17.7, []), ("y", 4.7, 6.5, 11.5, [(9.7, 10.6)]), ("y", 7.1, 9.2, 10.9, []), ("y", 7.9, 9.2, 10.9, []), ("y", 9.9, 6.4, 10.9, [(9.5, 10.5)]), ("y", 14.65, 6.4, 10.9, []), ("y", 16.15, 4.7, 10.9, [(9.8, 10.7)]), ("y", 17.75, 6.7, 7.6, []), ("y", 1.4, 11.1, 12.4, []), ("x", 12.4, .4, 1.5, []), ("x", 11.05, .4, 1.5, []),
  ("x", 12.65, 14.2, 16.9, []), ("x", 10.85, 1.5, 4.7, []), ("x", 10.9, 7.0, 10.0, []), ("x", 9.15, 5.9, 9.9, []), ("x", 7.2, .6, 4.7, []), ("x", 6.55, 4.7, 7.0, [(4.8, 5.9)]), ("x", 10.85, 16.1, 18.2, []), ("x", 8.85, 16.2, 18.2, [(16.35, 17.2)]), ("x", 7.6, 16.2, 18.2, []), ("x", 4.7, 16.0, 18.2, [(16.3, 17.2)])],
  step=[("y", 6.95, .3, 6.4), ("x", 6.45, 6.9, 14.7), ("y", 14.15, .3, 5.0), ("y", 14.65, 5.0, 6.4), ("y", 18.3, .3, 12.5), ("x", 12.5, 18.2, 22.2)]),
 "Al Naseem 4 bed": dict(pic="a4", org=(22, 1431), px=64, box=(.4, 22.1, .3, 21.6), floor=298, link="https://world.modon.com/api-gallery/uploads/pdfs/e7094ea8.pdf", inner=[
  ("y", 4.75, 11.7, 16.8, []), ("y", 7.85, 10.4, 15.3, [(10.6, 11.4)]), ("y", 9.85, 11.7, 15.3, []), ("y", 12.15, 3.0, 12.0, [(7.8, 9.2), (4.35, 5.3)]), ("y", 17.9, 4.3, 12.0, [(11.1, 11.9), (7.7, 9.2)]), ("y", 13.6, 6.6, 7.7, []), ("y", 15.5, 5.6, 7.2, [(5.7, 6.5)]), ("y", 16.55, 6.6, 7.7, []), ("y", 13.45, 3.7, 5.5, []), ("y", 15.0, 3.7, 5.6, [(3.9, 4.7)]),
  ("x", 15.25, 4.7, 9.9, []), ("x", 13.7, 4.8, 9.9, [(8.8, 9.55)]), ("x", 11.7, 4.7, 9.9, [(5.05, 5.8), (8.7, 9.5)]), ("x", 12.3, .5, 4.7, [(1.6, 2.4)]), ("x", 7.35, .5, 3.5, [(2.5, 3.3)]), ("x", 5.95, .5, 2.5, []), ("x", 7.7, 12.2, 13.65, [(12.5, 13.3)]), ("x", 7.2, 13.6, 16.6, []), ("x", 7.7, 16.5, 17.9, []), ("x", 5.55, 12.2, 17.9, []), ("x", 3.7, 13.4, 14.1, []), ("x", 3.7, 15.0, 17.9, [])],
  step=[("y", 3.55, 3.5, 10.3), ("x", 10.3, 3.5, 9.9), ("y", 9.85, 3.0, 10.4), ("x", 3.55, .4, 3.7), ("x", 3.05, 9.8, 12.2), ("y", 12.1, .3, 3.0), ("y", 17.9, .3, 4.3), ("x", 4.35, 18.0, 22.1), ("x", 11.9, 12.1, 22.1), ("y", 12.15, 12.0, 16.8), ("x", 16.75, 12.0, 18.0), ("y", 17.95, 16.8, 21.6)])}
W = lambda q: dict(axis=q[0], at=q[1], a=q[2], b=q[3], doors=q[4] if len(q) > 4 else [], z=(0, 3.5), t=.2)

def count(I, extra=()):
    """metres with 0, 1, 2 .. walls in front from the better side, as wide_check.line, walls in extra only stand in front"""
    n = np.zeros(6); own = lambda w, q: any(a <= q <= b for a, b in w["doors"])
    for w in I:
        for q in np.arange(w["a"] + .025, w["b"], .05):
            if not own(w, q): n[min(5, min(sum(1 for o in [*I, *extra] if o is not w and o["axis"] == w["axis"] and o["a"] <= q <= o["b"] and (o["at"] - w["at"]) * s > .02 and not own(o, q)) for s in (-1, 1)))] += .05
    return n

def table():
    import wide_check as K, villa_wide as X; f = open("results/oneside/big_plans.txt", "w")
    def say(*a): print(*a); print(*a, file=f)
    say(f"Ground floor, inner walls only. INNER_WALL={X.MODE}. net = without doors and openings\n{'':32s} rect m2  floor m2 | net m of wall | per m2 rect | per m2 real floor | first in line | at most one in front | with the stepped outer walls in front: first, at most one")
    def row(n, I, rect, floor, extra=None): c = count(I); s = c.sum(); e = count(I, extra) if extra else None; say(f"{n:32s} {rect:7.0f} {floor or rect:8.0f} | {s:8.1f} | {s / rect:.3f} | {s / (floor or rect):.3f} | {c[0] / s:.3f} | {c[:2].sum() / s:.3f}" + (f" | {e[0] / s:.3f}, {e[:2].sum() / s:.3f}" if extra else "")); return s, rect, floor or rect, c, e
    R = [row(n, [W(q) for q in p["inner"]], (p["box"][1] - p["box"][0]) * (p["box"][3] - p["box"][2]), p["floor"], [W(q) for q in p["step"]]) for n, p in P.items()]
    for k in X.COPIES: v = X.make(k); row(f"{X.COPIES[k]['name']} (H{k})", [w for w in v["WALLS"][4:] if w["z"][0] == 0], v["OUT"]["width"] * v["OUT"]["depth"], 0)
    t = lambda i: sum(r[i] for r in R); C = t(3); E = t(4); say(f"{'three large plans together':32s} {t(1):7.0f} {t(2):8.0f} | {t(0):8.1f} | {t(0) / t(1):.3f} | {t(0) / t(2):.3f} | {C[0] / C.sum():.3f} | {C[:2].sum() / C.sum():.3f} | {E[0] / E.sum():.3f}, {E[:2].sum() / E.sum():.3f}")
    V = [X.make(n) for n in range(600, 800)]; A = np.array([v["OUT"]["width"] * v["OUT"]["depth"] for v in V]); L = np.array([K.line(v) for v in V])
    for lo, hi in ((0, 999), (100, 200), (200, 300), (300, 400), (400, 700)): k = (A >= lo) & (A < hi); s = L[k].sum(0); d = L[k].sum(1) / A[k]; say(f"generator {lo:3d} to {hi} m2 ({k.sum():3d})    {A[k].mean():7.0f}          | {L[k].sum(1).mean():8.1f} | {s.sum() / A[k].sum():.3f} (5 to 95 % of villas {np.percentile(d, 5):.2f} to {np.percentile(d, 95):.2f}) | first {s[0] / s.sum():.3f} | {s[:2].sum() / s.sum():.3f}")

def check():
    """The check plans beside the generator at the present ROOMS setting: for every plan the 40 of 200 villas nearest in floor area"""
    import wide_check as K, villa_wide as X; f = open(f"results/oneside/big_plans_check_{X.ROOMS}.txt", "w"); V = [X.make(n) for n in range(600, 800)]; A = np.array([v["OUT"]["width"] * v["OUT"]["depth"] for v in V]); L = np.array([K.line(v) for v in V])
    def say(*a): print(*a); print(*a, file=f)
    say(f"ROOMS={X.ROOMS}, INNER_WALL={X.MODE}. all 200 villas: {L.sum() / A.sum():.3f} m per m2, first {L[:, 0].sum() / L.sum():.3f}, at most one {L[:, :2].sum() / L.sum():.3f}")
    for g, Q in (("set on", P), ("CHECK", CHECK)):
        T = []
        for n, p in Q.items(): c = count([W(q) for q in p["inner"]]); e = count([W(q) for q in p["inner"]], [W(q) for q in p["step"]]); k = np.argsort(abs(A - p["floor"]))[:40]; m = L[k].sum(0); T.append((c, e, p["floor"])); say(f"{g:7s} {n:20s} {p['floor']} m2 | real {c.sum() / p['floor']:.3f}, generator {m.sum() / A[k].sum():.3f} | first: real straight {c[0] / c.sum():.3f}, steps in front {e[0] / e.sum():.3f}, generator {m[0] / m.sum():.3f} | at most one: {c[:2].sum() / c.sum():.3f}, {e[:2].sum() / e.sum():.3f}, generator {m[:2].sum() / m.sum():.3f}")
        c, e = sum(t[0] for t in T), sum(t[1] for t in T); say(f"{g:7s} together {c.sum() / sum(t[2] for t in T):.3f} m per m2 | first {c[0] / c.sum():.3f} straight, {e[0] / e.sum():.3f} steps in front | at most one {c[:2].sum() / c.sum():.3f}, {e[:2].sum() / e.sum():.3f}")

def over(folder, out, Q=P):
    from PIL import Image, ImageDraw; S = []
    for p in Q.values():
        s = p.get("px", 70); im = Image.open(f"{folder}/g_{p['pic']}.png").convert("RGB"); d = ImageDraw.Draw(im); x0, y0 = p["org"]; X_ = lambda x: x0 + s * x; Y = lambda y: y0 - s * y
        def ln(ax, at, a, b, c, w): d.line(((X_(a), Y(at), X_(b), Y(at)) if ax == "x" else (X_(at), Y(a), X_(at), Y(b))), fill=c, width=w)
        for q in p["step"]: ln(*q[:4], (255, 140, 0), 9)
        for q in p["inner"]:
            e = [q[2], *[z for dd in sorted(q[4]) for z in dd], q[3]]; [ln(q[0], q[1], a, b, (0, 90, 255), 9) for a, b in zip(e[::2], e[1::2])]
        S.append(im)
    H = max(i.height for i in S); c = Image.new("RGB", (sum(i.width for i in S), H), "white"); x = 0
    for i in S: c.paste(i, (x, 0)); x += i.width
    c.resize((c.width // 2, c.height // 2)).save(out)

if __name__ == "__main__": check() if sys.argv[1:2] == ["check"] else over(*sys.argv[2:4], CHECK) if sys.argv[1:2] == ["overcheck"] else over(*sys.argv[2:4]) if sys.argv[1:2] == ["over"] else table()
