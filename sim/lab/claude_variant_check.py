"""Claude: does a changed house (sim/lab/variants/<name>.py) really differ in what the simulator gets, and in what? Builds the house as the far scan does and compares every built part: material, thickness, epsilon, area, place. No tracing.
  python sim/lab/claude_variant_check.py G502 front name1 name2 ...      (the word base is always built first)
A label such as w["mat"] is ignored when HARD=1 (found by Crane, 2026-12-23), so "the list changed" is not enough."""
import os, sys, io, contextlib, importlib, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; villa, side, *names = sys.argv[1:]
import tempfile, atexit, shutil; D = tempfile.mkdtemp(prefix="clew_check_"); atexit.register(shutil.rmtree, D, True)
os.environ.update(SCENE_DIR=D, VILLA=villa, SIDE=side, HARD="1", DRY="1", ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", DIST_M="21.82"); sys.argv = ["x", villa, side, "20", "check_noin"]; src = open(HERE + "/claude_far_card.py").read(); import mitsuba as mi; mi.set_variant("scalar_rgb")
NUM = []
def built(name):
    os.environ.update(VARIANT="" if name in ("base", "noin") else name, NOINNER="1" if name == "noin" else "0", VILLA=villa); out = io.StringIO()
    with contextlib.redirect_stdout(out):
        g = dict(__name__="c", __file__=HERE + "/claude_far_card.py"); exec(compile(src, "card", "exec"), g); import villa as V, walk_hollow as K; importlib.reload(V); importlib.reload(K); g["change_house"](V)
        V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]
        os.environ["VILLA"] = f"{villa}_check"; xml, objs = K.build("A_bnd"); os.environ["VILLA"] = villa
    R = {}
    for i, f in re.findall(r'<shape[^>]*id="([^"]+)".*?value="([^"]+\.ply)"', open(xml).read(), re.S):
        try: m = mi.load_dict(dict(type="ply", filename=f if os.path.isabs(f) else os.path.join(os.path.dirname(xml), f))); p = np.array(mi.traverse(m)["vertex_positions"]).reshape(-1, 3); R[i] = (round(float(m.surface_area()), 2), *np.round(p.min(0), 2), *np.round(p.max(0), 2))
        except Exception as e: R[i] = str(e)[:40]
    key = lambda n: {k: (repr(np.round(v, 4).tolist()) if isinstance(v, (float, complex, np.ndarray)) else repr(v)) for k, v in objs[n].items()}
    NUM.append(repr(sorted((k, repr(getattr(V, k, None))) for k in ("HB_SIG", "HB_EPS", "CUSTOM", "HARD_INFO", "EPSF"))))      # the numbers of the materials, which no shape shows
    return {n: (key(n), next((R[i] for i in R if n in i), None)) for n in objs}, [l for l in out.getvalue().splitlines() if "changed" in l]
B, _ = built("base"); print("base", len(B), "parts, with shape", sum(v[1] is not None for v in B.values()))
for n in names:
    try: X, say = built(n)
    except Exception as e: print(f"{n}: BROKEN {type(e).__name__} {str(e)[:120]}"); continue
    new, gone = [k for k in X if k not in B], [k for k in B if k not in X]; mat = [k for k in X if k in B and X[k][0] != B[k][0]]; geo = [k for k in X if k in B and X[k][0] == B[k][0] and X[k][1] != B[k][1]]
    print(f"{n}: {'NOTHING CHANGED IN THE BUILT HOUSE' if not (new or gone or mat or geo or NUM[-1] != NUM[0]) else 'ok'}{' (numbers of a material)' if NUM[-1] != NUM[0] else ''} | new {new[:5]} gone {gone[:5]} | material or thickness {mat[:5]} | shape {geo[:6]}")
