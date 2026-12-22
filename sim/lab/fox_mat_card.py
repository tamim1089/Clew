"""Group 18 MATERIALS, one card job. SIMULATED. G502 west from the 2.3 and 2.8 m poles, 20 m outside the garden wall, one house per material,
all in one process with one seed. Same tracer and same far-scan code as claude_far_card.py; no repo file is edited, everything is put on in memory.
  python3 -u sim/lab/fox_mat_card.py            trace, then score with Crane's rule C (untouched), table in /content/fox_mat/table.md
  python3 -u sim/lab/fox_mat_card.py check      no tracing: every text hook is found and the loss of each wall is printed
Environment set here (before any import): AIM=0.9 EVEN=1 UNION=2 SEED=42. BUDGET=28 minutes: a case is not started if it would not end in time.
MATERIAL VALUES (none measured on a UAE wall):
  dry block, 20 cm block     the project's drawn block (sim/hollow.py RANGE, sim/lab/block_shape.py)
  tiled                      dry block + 8 mm tile, eps 6-0.1j, on both faces (sim/lab/fox_materials.py row "tile 8 mm")
  gypsum                     ITU-R P.2040 plasterboard, two boards as one 25 mm sheet, the air gap left out
  concrete                   ITU-R P.2040 concrete, 10 cm
  glass                      ITU-R P.2040 glass, 10 mm partition
  damp block (inner)         eps x 1.5, loss tangent + 0.05: ASSUMED, as sim/lab/ant_wet_scan.py
  wet ground                 ITU-R P.2040 wet ground in place of medium dry
  water film                 1 mm of water, eps 76-12j, on outer and garden walls: textbook value from memory, GUESS"""
import os, sys, time, gc, inspect, runpy
os.environ.update(AIM="0.9", EVEN="1", UNION="2", SEED="42", ROWS="2.3,2.8", HARD="1", VILLA="G502", SIDE="west")
os.environ.setdefault("NEON_RAYS", "8000000")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
#        name        inner wall (mat, thickness, eps for the delay)   block thickness   extras     ordered by how common in UAE villas (my judgement)
CASES = [("dry",       None, .10, ()), ("tiled", None, .10, ("tile",)), ("block20", None, .20, ()), ("gypsum", ("itu_plasterboard", .025, 2.73), .10, ()),
         ("concrete",  ("itu_concrete", .10, 5.24), .10, ()), ("damp", None, .10, ("damp",)), ("glass", ("itu_glass", .010, 6.31), .10, ()),
         ("wetground", None, .10, ("wetground",)), ("film", None, .10, ("film",))]
CUR = {}
import hollow as H, block_shape as B
_draw = H.draw
def draw(kind, villa, damp):
    old = H.RANGE.copy()
    if kind == "in" and "damp" in CUR["x"]:
        H.RANGE.update(eps=tuple(v * 1.5 for v in old["eps"]), plaster_eps=tuple(v * 1.5 for v in old["plaster_eps"]), loss=tuple(v + .05 for v in old["loss"]))
    try:
        if kind == "in" and CUR["t"] == .20:                    # a 20 cm inner block is drawn like an outer one
            L, p = _draw("out", villa, 0.); p = dict(p, kind="in")
        else: L, p = _draw(kind, villa, damp)
    finally: H.RANGE.clear(); H.RANGE.update(old)
    w = L[0][1][0][0]
    def layer(thick, val): return (thick, [(w, lambda f, v=val: v + 0 * f)])
    sign = np.sign(np.imag(L[0][1][0][1](3.2e9))) or -1
    if kind == "in" and "tile" in CUR["x"]: L = [layer(.008, 6 + sign * .1j)] + L + [layer(.008, 6 + sign * .1j)]; p["plaster"] += .008
    if kind in ("out", "bnd") and "film" in CUR["x"]: L = [layer(.001, 76 + sign * 12j)] + L; p["plaster"] += .0005
    return L, p
H.draw = draw
src = inspect.getsource(H.ratios)
for a, b in (('f"hollow_{villa}_{MODE}.npz"', 'f"hollow_{villa}_{MODE}_{CUR[\'n\']}.npz"'), ('t = .10 if k == "in" else .20; es', 't = CUR["t"] if k == "in" else .20; es')):
    assert src.count(a) == 1, a; src = src.replace(a, b)
H.__dict__["CUR"] = CUR; exec(src, H.__dict__)

BUILD_HOOKS = (('add(f"wall_{g}_{axis}_{t:.2f}", quads, "hollow_block", t, V.HB_EPS * V.EPSF.get(g, 1.0) * PERT[2], axis, g)',
                '(add(f"wall_{g}_{axis}_{t:.2f}", quads, SWAP[0], SWAP[1], SWAP[2], axis, g) if g == "in" and SWAP else add(f"wall_{g}_{axis}_{t:.2f}", quads, "hollow_block", CUR_T if g == "in" else t, V.HB_EPS * V.EPSF.get(g, 1.0) * PERT[2], axis, g))'),
               ('"itu_medium_dry_ground"', 'GROUND'))
def build(K, case):
    s = inspect.getsource(K.build)
    for a, b in BUILD_HOOKS:
        assert s.count(a) == 1, a; s = s.replace(a, b)
    K.__dict__.update(SWAP=CUR["swap"], CUR_T=CUR["t"], GROUND="itu_wet_ground" if "wetground" in CUR["x"] else "itu_medium_dry_ground")
    exec(s, K.__dict__); return K.build(case)

def set_case(n, swap, t, x):
    CUR.update(n=n, swap=swap, t=t, x=x); H._T.clear(); H._S.clear()

def losses():
    f = np.linspace(1.6e9, 4.8e9, 17)
    for n, swap, t, x in CASES:
        set_case(n, swap, t, x)
        if swap:
            e, th = swap[2], swap[1]; a, b, c, d = {"itu_plasterboard": (2.73, 0, .0085, .9395), "itu_concrete": (5.24, 0, .0462, .7822), "itu_glass": (6.31, 0, .0036, 1.3394)}[swap[0]]
            z = a - 1j * c * (f / 1e9) ** d / (2 * np.pi * f * 8.854e-12); m = np.sqrt(z); r = (1 - m) / (1 + m); q = np.exp(-2j * np.pi * f / 3e8 * th * m); T = (1 - r * r) * q / (1 - r * r * q * q)
        else:
            kind = "out" if "film" in x else "in"; L, p = H.draw(kind, "G502", 0.)
            T = np.array([B.layers([(d, [(w, e(v)) for w, e in cc]) for d, cc in L], v, p["period"], N=6)[1] for v in f])
        print(f"  {n:10s} one way through the {'outer' if 'film' in x else 'inner'} wall, straight on: {-np.mean(20 * np.log10(np.abs(T))):5.1f} dB" + (" (ground only, wall as dry)" if "wetground" in x else ""), flush=True)

def run():
    card = open(os.path.join(HERE, "claude_far_card.py")).read()
    last = 'if os.environ.get("DRY") != "1": g["trace_hood_side"]'
    assert card.count(last) == 1
    card = card[:card.index(last)]
    sys.argv = ["claude_far_card.py", "G502", "west", "20", "far20_mat"]
    g = dict(__name__="card", __file__=os.path.join(HERE, "claude_far_card.py")); exec(compile(card, "claude_far_card", "exec"), g)
    old = "xml, objs = K.build(case_name)"; fn = g["s"]; assert fn.count(old) == 1      # the far-scan source as claude_far_card.py patched it
    fn = fn.replace(old, "xml, objs = BUILD(K, case_name)"); n = dict(__name__="far", __file__=os.path.join(HERE, "neon_hood_test.py"), BUILD=build); exec(compile(fn, "neon_hood_test_far", "exec"), n)
    budget = 60 * float(os.environ.get("BUDGET", "28")); t0 = time.time(); last_s = 0; done = []
    for name, swap, t, x in CASES:
        if done and time.time() - t0 + 1.1 * last_s + 120 > budget: print("out of time, not run from", name, flush=True); break
        set_case(name, swap, t, x); os.environ.update(VILLA="G502", SIDE="west"); t1 = time.time()
        n["trace_hood_side"]("G502", "west", g["dist"], 40.0, rays=int(os.environ["NEON_RAYS"]), rows_list=((2.3, 2.8),), tag_extra=f"far20_mat_{name}", mode="far")
        last_s = time.time() - t1; done.append(name); gc.collect(); print(f"== {name} traced in {last_s:.0f} s", flush=True); score(done)

def score(done):
    os.environ.update(VILLA="G502", SIDE="west")
    import crane_far_c as C
    os.makedirs("/content/fox_mat", exist_ok=True); rows = ["| material | wall level at true places, dB against face | change from dry | shown | wrong | lines m | passes 0.50 / 0.30 |", "|---|---|---|---|---|---|---|"]; base = None
    for name in done:
        q = C.load(f"/content/neon_out/raw_hollow_G502_west_far20_mat_{name}.npz"); M = C.lines(q, "C"); s, w, t, d = C.score(q, M)
        lv = [q["Az"][k, np.abs(q["v"] - z) <= .2].max() for k, m in enumerate(C.places(q)) for z in m]; lv = float(np.median(lv)); base = lv if base is None else base
        rows.append(f"| {name} | {lv:.1f} | {lv - base:+.1f} | {s:.2f} | {w:.2f} | {d:.1f} | {'yes' if s >= .5 and w <= .3 else 'no'} |")
        open("/content/fox_mat/table.md", "w").write("G502 west, 2.3 and 2.8 m pole, simulated, one seed.\n\n" + "\n".join(rows) + "\n")
    print("\n".join(rows), flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        w = open(os.path.join(HERE, "..", "walk_hollow.py")).read()
        for a, _ in BUILD_HOOKS: assert w.count(a) == 1, a
        print("build hooks found"); losses()
    else: run()
