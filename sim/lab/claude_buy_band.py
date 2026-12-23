"""Claude, after Lynx (lynx_now.py): the band on the buying list, on the aimed scans. Frozen rule (crane_far_v4 lines, limit -32 as for a hollow wall) on the aimed G502 scans cut to the bands we may buy or get a permit for.
Simulated, one house. Truth only scores. In memory, no scan written.   python sim/lab/claude_buy_band.py <west|front>"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_v4 as V4; warnings.filterwarnings("ignore")
R = V4.R; side = sys.argv[1]; OUT = "docs/debate/claude_buy_band.txt"; MEM = {}; _load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
def savez(p, *a, **k):
    if isinstance(p, str) and ("late_" in p or p.startswith("mem/")): MEM[p] = k
    else: _savez(p, *a, **k)
np.savez = savez
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H, f = z["H_hollow"], z["freqs"] / 1e9
x = z["tx"][:, 0].round(2); stops = np.unique(x); stop = np.searchsorted(stops, x)
every = lambda n: np.isin(stop, np.round(np.linspace(0, len(stops) - 1, n)).astype(int))
CASES = {"1.6-4.4": (f <= 4.4, None), "1.6-4.2": (f <= 4.2, None), "2.0-4.4": ((f >= 2.0) & (f <= 4.4), None), "1.6-4.4, 16 stops": (f <= 4.4, every(16))}
try: done = open(OUT).read()
except FileNotFoundError: done = ""
for name, (keep, sel) in CASES.items():
    tag = f"{side:5s} | {name} |"
    if tag in done: continue
    sel = np.ones(len(H), bool) if sel is None else sel
    p = f"mem/raw_hollow_G502_{side}_far20_pole_buyband.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=(H[sel] * keep[None, :]).astype(np.complex64), tx=z["tx"][sel], rx=z["rx"][sel])
    q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C"); s, w, t, d = R.score(q, M)
    line = f"{tag} stops {len(np.unique(stop[sel])):2d} of {len(stops)}, tones {keep.sum():3d} | shown {s:.2f} wrong {w:.2f} of {d:.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}"
    print(line, flush=True); open(OUT, "a").write(line + "\n")
