"""Lynx: rows redone for 20 m. Rule C frozen on the aimed G502 pole scans (simulated, 1.6 to 4.4 GHz), one change at a time. All in memory, no scan written.
Truth only scores.  python sim/lab/lynx_far_redo.py <west|front>   runs cases not yet in redo_runs.txt"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
side = sys.argv[1]; OUT = "docs/debate/agents/lynx/redo_runs.txt"; MEM = {}; _load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
def savez(p, *a, **k):
    if isinstance(p, str) and ("late_" in p or p.startswith("mem/")): MEM[p] = k
    else: _savez(p, *a, **k)
np.savez = savez
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); f = z["freqs"]; k = f <= 4.4e9; H = (z["H_hollow"] * k[None, :]).astype(np.complex64); n = len(H)
rg = np.random.default_rng(7); ph = lambda x: np.exp(1j * x).astype(np.complex64); w = (4 * np.pi * f / 299792458.)          # phase per metre of range error
gap = (f >= 2.4e9) & (f <= 2.48e9)
def fill():
    X = H.copy()
    for i in np.where(gap)[0]:                                  # straight line in the complex plane between the tones beside the gap
        a, b = np.where(gap)[0][0] - 1, np.where(gap)[0][-1] + 1; t = (i - a) / (b - a); X[:, i] = (1 - t) * H[:, a] + t * H[:, b]
    return X
order = np.lexsort((z["rx"][:, 0], z["tx"][:, 0])); drift = np.empty(n); drift[order] = .03 * np.sin(np.linspace(0, 2 * np.pi, n))
CASES = {"base": lambda: H, "gap 2.4-2.48 empty": lambda: H * ~gap[None, :], "gap 2.4-2.48 filled": fill,
         "tone phase 0.3 deg": lambda: H * ph(np.radians(.3) * rg.standard_normal(401))[None, :], "tone phase 5 deg": lambda: H * ph(np.radians(5) * rg.standard_normal(401))[None, :],
         "place error 5 deg 0.5 dB": lambda: H * (ph(np.radians(5) * rg.standard_normal(n)) * 10 ** (.5 * rg.standard_normal(n) / 20)).astype(np.complex64)[:, None],
         "sway 1 cm jitter": lambda: H * ph(np.outer(.01 * rg.standard_normal(n), w)), "sway 3 cm jitter": lambda: H * ph(np.outer(.03 * rg.standard_normal(n), w)),
         "sway 3 cm slow": lambda: H * ph(np.outer(drift, w)), "row 2.3 only": None, "row 2.8 only": None,
         "outline +5 cm": lambda: H, "outline -5 cm": lambda: H, "outline +20 cm": lambda: H, "outline -20 cm": lambda: H, "no garden drop": lambda: H,
         "channel error 5 deg 0.5 dB": lambda: H * chan()[:, None]}
def chan():                     # one fixed error per antenna pair of the unit (send-to-listen offset and both heights), the same at every stop
    _, i = np.unique(np.c_[z["rx"][:, 0] - z["tx"][:, 0], z["tx"][:, 2], z["rx"][:, 2]].round(2), axis=0, return_inverse=True); m = i.max() + 1; print("channels", m)
    return (ph(np.radians(5) * rg.standard_normal(m)) * 10 ** (.5 * rg.standard_normal(m) / 20)).astype(np.complex64)[i.ravel()]
try: done = open(OUT).read()
except FileNotFoundError: done = ""
def say(s): print(s, flush=True); open(OUT, "a").write(s + "\n")
for name, fn in CASES.items():
    tag = f"{side:5s} | {name} |"
    if tag in done: continue
    sel = np.abs(z["tx"][:, 2] - float(name.split()[1])) < .1 if fn is None else np.ones(n, bool)
    p = f"mem/raw_hollow_G502_{side}_far20_pole_lynx.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=(H if fn is None else fn()).astype(np.complex64)[sel], tx=z["tx"][sel], rx=z["rx"][sel])
    if name.startswith("outline"): MEM[p]["dist"] = z["dist"] + float(name.split()[1]) / 100       # the program is given a wrong distance; truth stays
    C.S.B_GHOST = -1. if name == "no garden drop" else .25
    q = C.load(p); M = C.lines(q, "C"); s, wr, t, d = C.score(q, M); extra = ""
    if name == "base":
        extra = " | truth shifted 5 cm {:.2f}, 20 cm {:.2f}, -20 cm {:.2f}".format(*[C.score(q, M, x)[0] for x in (.05, .2, -.2)])
        B = C.lines(q, "B"); sb = C.score(q, B); extra += f" | no garden drop (rule B): shown {sb[0]:.2f} wrong {sb[1]:.2f} of {sb[3]:.1f} m"
        P = C.places(q); got = {}
        for a, b in M: got.setdefault(a, []).append(b)
        face = [(i, m[0]) for i, m in enumerate(P) if m]; inner = [(i, x) for i, m in enumerate(P) for x in m[1:]]
        for nm, L in (("first wall", face), ("walls behind", inner)): extra += f" | {nm} {sum(any(abs(x - y) <= .2 for y in got.get(i, [])) for i, x in L) / max(len(L), 1):.2f} of {len(L) * .1:.1f} m"
    if name.startswith("row"): extra = " | marks " + ",".join(f"{a}:{b:.2f}:{int(any(abs(b - x) <= .3 for x in C.places(q)[a]))}" for a, b in M)
    say(f"{tag} shown {s:.2f} wrong {wr:.2f} of {d:.1f} m{extra}")
