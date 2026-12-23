"""ONE TALL POLE (numbers 5 and 98 of the list of 294). The echoes of several antenna heights at one stop are added as they are, then read by the frozen upstairs reader (rule C, -32 dB, nothing changed).
A wall stays at one distance for every height; an echo by way of the ground moves with the height, so it smears out. SIMULATED, seen houses, truth only scores. Mark in docs/debate/NIGHT.md, written before the scans.
  slot.sh python sim/lab/claude_tall_pole.py G903                  every stored height beside the 4.1 m row alone
  slot.sh python sim/lab/claude_tall_pole.py G903 --z 3.8,4.1,5.0  these heights only"""
import sys, os, io, glob, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_own_height as C
h = sys.argv[1]; only = [float(x) for x in sys.argv[sys.argv.index("--z") + 1].split(",")] if "--z" in sys.argv else None
s = open("sim/lab/raven_house.py").read(); ns = {}; exec(s[s.index("def pairs("):s.index("def readers(")], ns)      # its way of making one plan and counting, without running it

def heights(side):
    """{height: {(tx x, tx y, rx x, rx y): echo}} from every stored file of this side with heights over the upper floor's slab"""
    out = {}
    for f in sorted(glob.glob(f"results/neon/raw_hollow_{h}_{side}_far20_pole_back10_z[3-6]*_[3-6]?.npz")):
        d = np.load(f)
        for t, r, H in zip(d["tx"], d["rx"], d["H_hollow"]):
            if abs(t[2] - r[2]) < .02: out.setdefault(round(float(t[2]), 1), {})[tuple(np.round([t[0], t[1], r[0], r[1]], 2))] = H
    return out

def tall(side, zs):
    """a file like the 4.1 m row's, with the mean over the heights in place of its echoes"""
    p, _ = C.row41(h, side); d = dict(np.load(p)); Z = heights(side); use = [z for z in sorted(Z) if zs is None or any(abs(z - x) < .02 for x in zs)]
    key = [tuple(np.round([t[0], t[1], r[0], r[1]], 2)) for t, r in zip(d["tx"], d["rx"])]; miss = {z: sum(k not in Z[z] for k in key) for z in use}
    assert not any(miss.values()), f"stops missing: {miss}"
    d["H_hollow"] = np.mean([[Z[z][k] for k in key] for z in use], 0).astype(np.complex64)
    q = f"{C.TMP}/raw_hollow_{h}_{side}_far20_row{len(use):02d}0.npz"; np.savez(q, **d); return q, use

def score(files):
    sides = []
    for f in files:
        with contextlib.redirect_stdout(io.StringIO()): q = C.load(f); q["lim"] = C.UP_LIMIT; sides.append((q, C.O.lines(q)))
    D = ns["plan"](sides, 0.); ns_C = C; a = ns["strict"](ns_C, sides, D, "up"); m = ns["strict"](ns_C, sides, D, "up", 1.)[:2]
    sh, wr, mv = a[0] / max(a[1], 1), a[2] / max(a[3], 1), m[0] / max(m[1], 1)
    return f"shown {sh:.2f} of {a[1] * .1:.1f} m, wrong {wr:.2f} of {a[3] * .1:.1f} m, moved {mv:.2f}  {'met' if sh >= .3 and wr <= .3 and mv < .05 else 'not met'}" + ("" if len(sides) == 2 else "  (one man, a look)")

if __name__ == "__main__":
    S = [x for x in ("front", "back") if C.row41(h, x)[0] and len(heights(x)) > 1]
    if not S: sys.exit(f"{h}: only one height stored")
    print(f"{h} upstairs, 4.1 m alone      : {score([C.row41(h, x)[0] for x in S])}", flush=True)
    T = [tall(x, only) for x in S]; print(f"{h} upstairs, {len(T[0][1])} heights added: {score([t[0] for t in T])}   heights {T[0][1]}")
