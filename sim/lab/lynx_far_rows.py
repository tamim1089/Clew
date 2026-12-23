"""Lynx: mass rows on the aimed G502 20 m pole scans (simulated, one house). Rule C frozen (-32 dB). In memory, truth only scores.
  python -B sim/lab/lynx_far_rows.py <west|front> <case> [case...]   cases: base ramp low high holes10_N holes20_N fill10_N"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C, crane_far_v4 as V4; warnings.filterwarnings("ignore")
side = sys.argv[1]; MEM = {}; _load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
def savez(p, *a, **k):
    if isinstance(p, str) and ("late_" in p or p.startswith("mem/")): MEM[p] = k
    else: _savez(p, *a, **k)
np.savez = savez
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); f = z["freqs"]; H = z["H_hollow"].astype(np.complex64)
def holes(share, seed, fill):
    g = np.random.default_rng(seed); out = g.choice(np.arange(1, len(f) - 1), int(share * len(f)), replace=False); X = H.copy()
    if not fill: X[:, out] = 0; return X
    keep = np.setdiff1d(np.arange(len(f)), out)
    for i in out: a, b = keep[keep < i][-1], keep[keep > i][0]; t = (i - a) / (b - a); X[:, i] = (1 - t) * H[:, a] + t * H[:, b]
    return X
def marks(name):
    MEM.clear(); p = f"mem/raw_hollow_G502_{side}_far20_pole_lynxr.npz"; d = dict(z, H_hollow=H)
    if name == "low": d["H_hollow"] = H * (f <= 3.2e9)[None, :].astype(np.complex64)
    if name == "high": d["H_hollow"] = H * (f > 3.2e9)[None, :].astype(np.complex64)
    if name.startswith(("holes", "fill")):
        kind, n = name.split("_"); d["H_hollow"] = holes(int(kind[-2:]) / 100, int(n), kind.startswith("fill"))
    if name == "ramp":                           # program told the walk drifts 5 cm toward the house, end to end
        x = z["tx"][:, 0].astype(float); e = .05 * (x - x.min()) / np.ptp(x)          # the program ignores the across position in the file, so the error goes into the echoes
        d["H_hollow"] = H * np.exp(-1j * np.outer(e, 4 * np.pi * f / 299792458.)).astype(np.complex64)
    if name == "own":
        sel = np.abs(z["rx"][:, 0] - z["tx"][:, 0]) <= .1; print(f"   close pairs kept {sel.sum()} of {len(sel)}")
        d.update(H_hollow=H[sel], tx=z["tx"][sel], rx=z["rx"][sel])
    MEM[p] = d; q = V4._load(p); q["lim"] = -32.; return q, V4.lines(q, "C")
def got_of(M):
    g = {}
    for k, p in M: g.setdefault(k, []).append(p)
    return g
def report(name):
    q, M = marks(name); s, w, t, dr = C.score(q, M); got = got_of(M)
    print(f"{side} {name}: shown {s:.2f} wrong {w:.2f} of {dr:.1f} m", flush=True)
    if name == "base":
        import villa as V
        st = V.STAIRS; xr, yr = st["x"], (st["y0"], st["y0"] + st["n"] * st["run"]); ar, dr_ = (xr, yr) if side == "front" else (yr, xr); G = {True: [0, 0], False: [0, 0]}; P_ = C.places(q)
        for k, p_ in M:
            by = ar[0] - 1 <= q["u"][k] <= ar[1] + 1 and dr_[0] - 1 <= p_ <= dr_[1] + 1
            G[by][0] += not any(abs(y - p_) <= .3 for y in P_[k]); G[by][1] += 1
        print(f"   marks within 1 m of the stairs: {G[True][0]} wrong of {G[True][1]}; elsewhere {G[False][0]} wrong of {G[False][1]}")
    if name in ("low", "high"):
        np.save(f"/tmp/claude-1000/s/314614984985/scratchpad/lynx_{side}_{name}.npy", np.array(M))
    if name not in ("base", "ramp"): return
    mid = float(np.median(q["u"]))
    for nm, sel in (("first half", q["u"] < mid), ("second half", q["u"] >= mid)):
        e = [min((p - w_["at"] for w_ in q["W"] if w_["a"] < q["u"][k] < w_["b"]), key=abs, default=9) for k, p in M if sel[k]]
        e = [x for x in e if abs(x) <= .3]; print(f"   {nm}: median depth error {100 * np.median(e) if e else 0:+.1f} cm over {len(e)} marks")
    if name != "base": return
    P = C.places(q)
    near, far, gn, gf, door = [], [], [], [], []
    for w_ in q["W"]:
        cuts = [w_["a"]] + [x for d_ in w_["doors"] for x in d_] + [w_["b"]]
        for a, b in zip(cuts[::2], cuts[1::2]):
            lanes = [k for k, x in enumerate(q["u"]) if a < x < b and any(abs(m - w_["at"]) <= .2 for m in P[k])]
            hit = [any(abs(p - w_["at"]) <= .2 for p in got.get(k, [])) for k in lanes]
            print(f"   piece {w_['name']} {a:.2f}-{b:.2f} ({b - a:.2f} m, depth {w_['at']:.2f}): {sum(hit)} of {len(hit)} lanes")
            for k, h in zip(lanes, hit):
                by = any(min(abs(q['u'][k] - e_) for e_ in d_) <= .5 for d_ in w_["doors"]); (near if by else far).append(h)
                if w_["z"][0] < 1: (gn if by else gf).append(h)
        if w_["z"][0] < 1:
            for a, b in w_["doors"]:
                for k, x in enumerate(q["u"]):
                    if a + .2 < x < b - .2 and any(abs(m - w_["at"]) <= .2 for m in P[k]) is False: door.append(any(abs(p - w_["at"]) <= .2 for p in got.get(k, [])))
    print(f"   lanes within 0.5 m of a door edge: {sum(near)} of {len(near)} shown; other lanes: {sum(far)} of {len(far)} | ground floor only: {sum(gn)} of {len(gn)} and {sum(gf)} of {len(gf)} | lines at wall depth inside open doorways: {sum(door)} of {len(door)}")
def shift():
    A, B = (got_of(marks(n)[1]) for n in ("low", "high"))
    for reach in (.3, .5):                      # pair = nearest 3.2-4.8 GHz line in the same lane, kept if within reach metres of the 1.6-3.2 GHz line
        d = [min(B[k], key=lambda y: abs(y - p)) - p for k, ps in A.items() if k in B for p in ps]; d = np.array([x for x in d if abs(x) <= reach])
        print(f"{side} shift high-low, pairs within {reach} m: {len(d)}, median {100 * np.median(d):+.1f} cm, 9 in 10 within {100 * np.quantile(abs(d), .9):.0f} cm", flush=True)
for name in sys.argv[2:]: shift() if name == "shift" else report(name)
