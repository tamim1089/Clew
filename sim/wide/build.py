"""Writes the copies in this folder from the originals, with the house width read from the villa in place of 15 m. The originals are only read. Every replacement must fit exactly the stated number of times, else nothing is written.
The copies write to folders of their own: scans data/oneside/wide, small copies results/oneside/around/profile_wide. A stepped outline is NOT handled. hollow.py gets a fifth kind of block, in20: a dry 20 cm inner wall (sim/villa_wide.py, INNER_WALL). The 15 in lines.py (line 106) and lines4.py (line 154) is a strength limit, no width: not touched.
Usage: python sim/wide/build.py          write      python sim/wide/build.py stale      have the originals changed since?"""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE); WV = '(V.OUT["width"] if V.OUT else 15.0)'; DV = 'next(w["at"] for w in V.WALLS if w["name"] == "back")'
R = {"walk_hollow": ("", [("X0, X1 = -3.0, 18.0", f"X0, X1 = -3.0, {WV} + 3.0", 1), ('14.75 + V.GAPS["east"]', f'{WV} - .25 + V.GAPS["east"]', 1),
        ("(15 + g, -g, 0), (15 + g, 12 + g, 0), (-g, 12 + g, 0)", f"({WV} + g, -g, 0), ({WV} + g, max(12, {DV} - .5) + g, 0), (-g, max(12, {DV} - .5) + g, 0)", 1), ("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n", "", 1)]),      # depth: up to 12.5 m the plate stays as it was
     "hollow": ("", [('KINDS = ("out", "bnd", "in", "nb")', 'KINDS = ("out", "bnd", "in", "nb", "in20")', 1), ('if damp and kind != "in":', 'if damp and kind not in ("in", "in20"):', 1), ('f"hollow_{villa}_{MODE}.npz"', 'f"hollow_wide_{villa}_{MODE}_{V.HB_EPS}_{int(any(w.get(\'grp\') == \'in20\' for w in V.WALLS))}.npz"', 1), ('("out", "bnd", "in").index(', 'KINDS.index(', 1), ("range(8, len(TT), 2)", "range(2 * len(KINDS), len(TT), 2)", 1), ("(e_ < 8)", "(e_ < 2 * len(KINDS))", 1), ("(e_ >= 8)", "(e_ >= 2 * len(KINDS))", 1),
        ("(v[:, 0] < 15.05)", f"(v[:, 0] < {WV} + .05)", 1), ('sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))\n', "", 1)]),
     "hollow_rims": ("", [("(v[:, 0] < 15.05)", f"(v[:, 0] < {WV} + .05)", 1)]),
     "around_hollow": ("lab", [("W = 15.0;", f"W = {WV};", 1), ("sys.path[:0] = [os.path.dirname(HERE)]\n", "\n", 1), ("np.allclose(to_house(\"east\", [[3, 1]]), [[14, 3]])", "np.allclose(to_house(\"east\", [[3, 1]]), [[W - 1, 3]])", 1), ('out = os.path.join(K.DATA, f"walk_', 'os.makedirs(os.path.join(K.DATA, "wide"), exist_ok=True); out = os.path.join(K.DATA, "wide", f"walk_', 1)]),
     "around": ("lab", [("W = 15.0;", f"W = {WV};", 1), ("[[14, 3]]", "[[W - 1, 3]]", 1), ("def trace(name):\n", 'def trace(name):\n    raise SystemExit("trace with around_hollow.py; this copy only gives the scoring its width")\n', 1), ("sys.path[:0] = [os.path.dirname(HERE)]\n", "\n", 1)]),
     "scan_small": ("lab", [('(15.0, V.OUT["depth"]) if side in ("back", "front") else (V.OUT["depth"], 15.0)', '(V.OUT["width"], V.OUT["depth"]) if side in ("back", "front") else (V.OUT["depth"], V.OUT["width"])', 1), ("; sys.path[:0] = [os.path.dirname(HERE), HERE]\n", "\n", 1), ('"results/oneside/around/profile")', '"results/oneside/around/profile_wide")', 1), ('"/content/out/results/oneside/around/profile_hollow"', '"/content/out/results/oneside/around/profile_wide_hollow"', 1), ('"data/oneside", f"walk_', '"data/oneside/wide", f"walk_', 1)]),
     "tidy": ("lab", [("np.arange(0, 16, 0.05)", "np.arange(0, 32, 0.05)", 1)]), "lines4_close": ("lab", [("np.arange(0, 16, .05)", "np.arange(0, 32, .05)", 1)]),
     "lines4_stand": ("lab", [("FAR, SHIFT = .5, .05, 14.0, .087", "FAR, SHIFT = .5, .05, 30.0, .087", 1)]),
     "lines4_echo": ("lab", [('c = "import json,lines as L', 'c = "import sys;sys.path.insert(0,%r);import use;import json,lines as L' + '" % os.path.dirname(os.path.abspath(__file__)) + "', 1)])}


def text(n):
    p = os.path.join(SIM, R[n][0], n + ".py"); s = open(p).read(); md = hashlib.md5(s.encode()).hexdigest()
    for a, b, k in R[n][1]: assert s.count(a) == k, f"{n}: found {s.count(a)} times: {a[:70]}"; s = s.replace(a, b)
    return f"# COPY for houses of any width, written by sim/wide/build.py from sim/{R[n][0] + '/' if R[n][0] else ''}{n}.py, md5 {md}. Do not edit here.\nimport os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use\n" + s


if __name__ == "__main__":
    T = {n: text(n) for n in R}; F = lambda n: os.path.join(HERE, n + ".py")
    if sys.argv[1:] == ["stale"]: print({n: "same" if os.path.exists(F(n)) and open(F(n)).read() == t else "CHANGED, build again" for n, t in T.items()}); sys.exit()
    for n, t in T.items(): compile(t, n, "exec"); open(F(n), "w").write(t); print(n, "written")
