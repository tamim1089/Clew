"""Is a finished scan sound? Looks for echoes whose strength follows from geometry and says OK, FAULTY or NOT TESTABLE per file and antenna row. Simulated scans, works on the small copies (scan_small.py).
Echoes, over plain wall only (0.5 m clear of windows and doors), all relative to the middle outer wall echo of that height pair; r = echo of a wall straight on at 3.2 GHz, a = walking distance:
  outer wall        0 dB
  garden wall copy  depth GAP, r_house r_garden a/(a+GAP), only where both antennas are 0.2 m or more under the garden wall's top
  neighbour copy    depth d, r_house r_neighbour a/(a+d), only where both are 0.2 m or more over it and the neighbour stands opposite
Missing = more than 10 dB too weak. FAULTY = more than 5 % of the places miss an echo. An echo is left out where another known echo lies within 0.2 m of it.
OK says only that these outside echoes are all there.
First line per file: how it was made. FAULTY when paths_wanted is missing or a window's list was full, or the duplicate table is missing or under 268,435,456 slots, or rays are not 8,000,000, or s_fix is missing or not 1, or edge_mix is missing or not 2, or joints, rim_pairs, edge_tones or hollow_rims is missing or not 1 (the last two since 2026-12-22 11:05).
Second table, inside: the first inner wall in line, passage of the outer wall there and back x r_inner x a/(a+p), over plain block with nothing known in the way or at the same depth. INSIDE FAULTY = more than 10 % of the places over 10 dB too weak. Not judged: under a copy or a ground echo (outer wall, outdoor unit), cancelled by ceiling or floor, over 10 dB too strong. It does not change the exit code.
Usage: python sim/lab/scan_check.py [file or villa name ...]      no name = every scan at home. Ends with 1 if a file is FAULTY."""
import os, sys, glob, re, subprocess; os.environ["HARD"] = "1"; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
DIR = os.path.join(ROOT, "results/oneside/around/profile"); LOST, SHARE, LEAST = 10., .05, 8

def made(q):
    """Was the scan traced with room for everything? Returns the faults as text, empty = sound. paths_wanted: one line (wanted, room) per window."""
    e = []
    if "paths_wanted" not in q: e.append("paths_wanted missing")
    else:
        w = np.asarray(q["paths_wanted"], float)
        if w.ndim != 2 or w.shape[-1] != 2 or not len(w): e.append(f"paths_wanted has no room column (shape {w.shape})")
        elif (w[:, 0] >= w[:, 1]).any(): e.append(f"path list full in {(w[:, 0] >= w[:, 1]).sum()} of {len(w)} windows")
    if "rays" not in q: e.append("rays missing")
    elif int(q["rays"]) != 8000000: e.append(f"rays {int(q['rays']):,}")
    if "s_fix" not in q: e.append("s_fix missing")
    elif str(np.asarray(q["s_fix"]).item()) not in ("1", "True", "1.0"): e.append(f"s_fix is {q['s_fix']}")
    for k in ("joints", "rim_pairs", "edge_tones", "hollow_rims", "short_bounces"):
        if k not in q: e.append(f"{k} missing")
        elif str(np.asarray(q[k]).item()) != "1": e.append(f"{k} is {q[k]}")
    if "edge_mix" not in q: e.append("edge_mix missing")
    elif str(np.asarray(q["edge_mix"]).item()) != "2": e.append(f"edge_mix is {q['edge_mix']}")
    if "spec_table" not in q: e.append("spec_table missing")
    elif int(q["spec_table"]) < 268435456: e.append(f"spec_table only {int(q['spec_table']):,}")
    return e

def check(v, files):
    os.environ["VILLA"] = v; import villa as V, seams
    r = {g: abs(seams.reflection(V.HB_EPS * V.EPSF[g], V.HB_SIG[g], .2, 3.2e9)) for g in ("out", "bnd")}; dB = lambda q: 20 * np.log10(q + 1e-12); bad = 0
    for fn in files:
        n = re.sub(rf"^{v}_|\.npz$", "", os.path.basename(fn)); s = next((k for k in ("west", "east", "back", "front") if n.startswith(k)), "front"); q = np.load(fn); S, x, d, z = np.abs(q["S"].sum(-1)), q["x"], q["d"], q["z"]; a, g = float(q["dist"]), V.GAPS[s]; L = 15. if s in ("back", "front") else V.OUT["depth"]; e_ = made(q)
        print(f"{v} {n:10s} made {'FAULTY       ' + ', '.join(e_) if e_ else 'OK'}", flush=True); bad += bool(e_)
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(s, s)); nb = V.OUT["neighbours"].get(s); H = V.BOUNDARY_H; at = lambda i, D: S[i][:, np.abs(d - D) < .12].max(1); rows = {}
        for i, (z0, z1) in enumerate(z): rows.setdefault("low" if z1 < 1 else "mid" if z1 < 1.9 else "2 m" if z1 < 2.5 else "3 m" if z1 < 3.4 else "up", []).append(i)
        for row, I in rows.items():
            zz = z[I].astype(float); ok = (x > .6) & (x < L - .6); w_ = [w for w in o["windows"] if w[2] - 1 < zz.max() and w[3] + 1 > zz.min()] + [w for w in o["doors"] if zz.min() < 3.5]
            for w in w_: ok &= ~((x > w[0] - .5) & (x < w[1] + .5))
            for u in V.FURNITURE:                                       # outdoor units in front of the wall hide it
                b = u["box"]; p, off = {"front": (b[:2], -b[2]), "back": (b[:2], b[3] - V.OUT["depth"]), "west": (b[2:4], -b[0]), "east": (b[2:4], b[1] - 15.)}[s]
                if .15 < off < a and b[4] - .3 < zz.max() and b[5] + .3 > zz.min(): ok &= ~((x > p[0] - .5) & (x < p[1] + .5))
            gd = ok.copy()
            if s == "front":
                for w in V.BOUNDARY["doors"]: gd &= ~((x > w[0] - .5) & (x < w[1] + .5))
            E = [("outer wall", 0., 1., ok, lambda p: True), ("garden copy", g, r["out"] * r["bnd"] * a / (a + g), gd, lambda p: p.max() <= H - .2)]; known = [g, 2 * g - a, 2 * g]
            if nb: E.append(("neighbour copy", nb["d"], r["out"] ** 2 * a / (a + nb["d"]), ok & (x > nb["a"] + 1) & (x < nb["b"] - 1), lambda p: p.min() >= H + .2)); known += [nb["d"], nb["d"] - a, nb["d"] - 2 * a]
            out, state = [], "NOT TESTABLE"
            for name, D, e, m, can in E:
                J = [i for i in I if can(z[i])]
                if not J or m.sum() < LEAST or D > d[-1] - .2: continue
                if D and any(0 < abs(D - k) < .2 for k in known): out.append(f"{name}: other echo on top"); continue
                y = np.concatenate([dB(at(i, D)[m] / np.median(at(i, 0.)[ok])) for i in J]) - dB(e); lost = (y < -LOST).mean(); out.append(f"{name} {dB(e):.0f} dB: off by {np.median(y):+.0f}, missing {lost:.2f} of {len(y)}")
                if name != "outer wall" or lost > SHARE: state = "FAULTY" if lost > SHARE or state == "FAULTY" else "OK"
            bad += state == "FAULTY"; print(f"{v} {n:10s} {row:4s} {state:12s} rays {int(q['rays']) / 1e6:g}M {str(q['ray_share']):20s} " + "; ".join(out), flush=True)
    return bad

def inside(v, files):
    os.environ["VILLA"] = v; import villa as V, villa_hard as VH, walk as W, seams
    from up_subtract import tones
    dB = lambda q: 20 * np.log10(q + 1e-12); Dp = V.OUT["depth"]; inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]
    def through(eps, sig, t, f=3.2e9): e = eps - 1j * sig / (2 * np.pi * f * 8.8541878128e-12); n = np.sqrt(e); r = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * f / 299792458. * t * n); return abs((1 - r * r) * q / (1 - r * r * q * q))
    eo, ei = V.HB_EPS * V.EPSF["out"], V.HB_EPS * V.EPSF["in"]; ro, ri = abs(seams.reflection(eo, V.HB_SIG["out"], .2, 3.2e9)), abs(seams.reflection(ei, V.HB_SIG["in"], .1, 3.2e9)); add = .2 * (np.sqrt(eo) - 1)
    def flat(f, up, e, t):
        """Vertical wave on a flat sheet, `up` = sine of the angle to it, permittivity e at f, thickness t (None = ground)"""
        c = np.sqrt(e - 1 + up ** 2); r = (e * up - c) / (e * up + c); u = 0 if t is None else np.exp(-4j * np.pi * f / 299792458. * t * c); return r * (1 - u) / (1 - r * r * u)
    lossy = lambda f, a, b, c, d: a * (f / 1e9) ** b - 1j * c * (f / 1e9) ** d / (2 * np.pi * f * 8.8541878128e-12)                  # ITU-R P.2040 materials
    gyp = V.CEILINGS[0][0][2] if V.CEILINGS else None                               # hung gypsum ceiling, 12.5 mm
    def partners(R, h):
        """Strength of a wall at distance R together with its double bounces over the next sheet above and below (hung ceiling, slab, floor), wall alone = 1 (largest value within 0.1 m, as it is read from the scan)"""
        e = np.linspace(-.1, .1, 21)[:, None, None]; g = w * np.exp(-2 * W.BLOCK_SLOPE * .2 * (F - 3.2e9)); s = np.exp(4j * np.pi * F * e / 299792458.) + 0j
        slab, floor, hung = (V.SLABS[0]["z"], lossy(F, 5.24, 0, .0462, .7822), V.SLAB_T), (0., lossy(F, 15., -.1, .035, 1.63), None), (gyp, lossy(F, 2.73, 0, .0085, .9395), .0125)
        for at, eps, t in (slab, floor) if gyp is None else (hung, floor) if h < gyp else (slab, hung):
            H = abs(at - h); Q = np.hypot(R, H); s = s + flat(F, H / Q, eps, t) * R / Q * 10 ** (-2 * 12 * (np.degrees(np.arctan2(H, R)) / 65) ** 2 / 20) * np.exp(4j * np.pi * F * (e - Q + R) / 299792458.)
        return np.abs((s * g).sum((1, 2))).max() / g.sum()
    for fn in files:
        n = re.sub(rf"^{v}_|\.npz$", "", os.path.basename(fn)); s = next((k for k in ("west", "east", "back", "front") if n.startswith(k)), "front"); q = np.load(fn); S, x, d, z = np.abs(q["S"].sum(-1)), q["x"], q["d"], q["z"]; a, g = float(q["dist"]), V.GAPS[s]; L = 15. if s in ("back", "front") else Dp
        F = tones(q["f"] * 1e9); w = np.hanning(len(F) + 2)[1:-1][:, None]; slope = (w * np.exp(-2 * W.BLOCK_SLOPE * .2 * (F - 3.2e9))).sum() / (w * np.ones_like(F)).sum(); base = through(eo, V.HB_SIG["out"], .2) ** 2 * slope * ri / ro
        o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(s, s)); ax = "x" if s in ("back", "front") else "y"; place = dict(front=lambda q: q, west=lambda q: q, back=lambda q: Dp - q, east=lambda q: 15. - q)[s]
        nb = V.OUT["neighbours"].get(s); known = [g, 2 * g - a, 2 * g] + ([nb["d"] - 2 * a, nb["d"] - a, nb["d"], 2 * nb["d"] - a] if nb else []); I0 = np.abs(d) < .12; rows = {}
        for i, (z0, z1) in enumerate(z): rows.setdefault("low" if z1 < 1 else "mid" if z1 < 1.9 else "2 m" if z1 < 2.5 else "3 m" if z1 < 3.4 else "up", []).append(i)
        t_ = V.STAIRS; steps = [(*t_["x"], t_["y0"] + k * t_["run"], t_["y0"] + (k + 1) * t_["run"], k * t_["rise"], (k + 1) * t_["rise"]) for k in range(t_["n"])]      # concrete steps hide a wall behind them (G502 front, 3 m row: 9 of 11 missing places)
        units = []                                                              # things on the ground outside: front face and ground send the wave back like a corner
        for u in V.FURNITURE:
            b = u["box"]; lo, hi, off = {"front": (*b[:2], -b[2]), "back": (*b[:2], b[3] - Dp), "west": (*b[2:4], -b[0]), "east": (*b[2:4], b[1] - 15.)}[s]
            if .15 < off < a and b[4] < .3: units.append((lo, hi, off))
        block = lambda w, x_, z0, z1, m: any(c[0] + m <= x_ <= c[1] - m and c[2] <= z0 and z1 <= c[3] for c in merge(VH.cells(w, V.FLOOR, V.DOOR_TOP)["block"]))
        for row, I in rows.items():
            Y, per, hid, top, loud = [], {}, 0, 0, 0
            for i in I:
                z0, z1 = float(z[i].min()), float(z[i].max()); ref = np.median(S[i][:, I0].max(1)[(x > .6) & (x < L - .6)])
                if z1 > 3.4: continue
                h = (z0 + z1) / 2; ground = np.hypot(a, h) - a                      # the outer wall's own ground echo
                for j, x_ in enumerate(x):
                    if not .6 < x_ < L - .6 or not block(o, x_, z0, z1, .3): continue
                    if any(u[0] - .5 < x_ < u[1] + .5 and u[2] - .5 < z1 and u[3] + .5 > z0 for u in o["windows"]) or any(u[0] - .5 < x_ < u[1] + .5 for u in o["doors"]): continue
                    C = sorted((place(w["at"]), w["name"], k) for k, w in enumerate(inn) if w["axis"] == ax and w["a"] - .3 < x_ < w["b"] + .3)
                    if not C: continue
                    p, name, k = C[0]; w_ = inn[k]
                    if not block(w_, x_, z0, z1, .3) or any(u[0] - .3 < x_ < u[1] + .3 for u in w_["doors"]) or (len(C) > 1 and C[1][0] - p < .3) or p + add > d[-1] - .2: continue
                    if any(w["axis"] != ax and abs(w["at"] - x_) < .35 and min(place(w["a"]), place(w["b"])) < p - .05 for w in inn): continue      # the wave runs along inside a wall that points away from the antenna and hides what is behind
                    def near(b): lo, hi, u, t = (b[0], b[1], place(b[2]), place(b[3])) if ax == "x" else (b[2], b[3], place(b[0]), place(b[1])); return lo - .3 < x_ < hi + .3 and max(u, t) > -a and min(u, t) < p - .02 and b[4] - .2 < z1 and b[5] + .2 > z0
                    if any(near(b_) for b_ in [u["box"] for u in V.FURNITURE if u.get("cls") != "gate"] + steps): continue
                    D = p + add + float(os.environ.get('SHIFT', 0))                 # SHIFT: test of the check itself, looks beside the wall
                    if any(abs(D - k_) < .3 for k_ in known + [ground] + [np.hypot(a - off, h) - a for lo, hi, off in units if lo - .1 < x_ < hi + .1]): hid += 1; continue
                    pair = partners(a + p, (z0 + z1) / 2)
                    if pair < .4: top += 1; continue                                # ceiling and floor echo cancel the wall's own: weak for a good reason, nothing to judge
                    y = dB(S[i][j, np.abs(d - D) < .1].max() / ref) - dB(base * pair * a / (a + p))
                    if y > LOST: loud += 1; continue                               # something else is louder there: the wall cannot be judged
                    Y.append(y); per.setdefault((name, round(p, 2), round(dB(base * a / (a + p)))), []).append(y)
            Y = np.array(Y); t = "NOT TESTABLE" if len(Y) < 15 else "INSIDE FAULTY" if (Y < -LOST).mean() > .10 else "INSIDE OK"
            print(f"{v} {n:10s} {row:4s} {t:14s}" + (f"missing {(Y < -LOST).mean():.2f} of {len(Y)}, off by {np.median(Y):+.0f}; " if len(Y) else "") + f"under a copy {hid}, cancelled by ceiling or floor {top}, too strong {loud}; " + "; ".join(f"{k[0]} at {k[1]} m ({k[2]} dB): {np.median(y):+.0f}, {np.mean(np.array(y) < -LOST):.2f} of {len(y)}" for k, y in per.items()), flush=True)

def merge(C):
    """Block pieces that touch become one, first upwards, then along the wall."""
    for lo, hi, a, b in ((2, 3, 0, 1), (0, 1, 2, 3)):
        C = sorted(C, key=lambda c: (c[a], c[b], c[lo])); out = []
        for c in C:
            if out and out[-1][a] == c[a] and out[-1][b] == c[b] and abs(out[-1][hi] - c[lo]) < 1e-6: q = list(out[-1]); q[hi] = c[hi]; out[-1] = tuple(q)
            else: out.append(tuple(c))
        C = out
    return C

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--in": inside(sys.argv[2], sys.argv[3:]); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == "--one": sys.exit(min(1, check(sys.argv[2], sys.argv[3:])))
    want = sys.argv[1:]; F = {}
    for f in sorted(glob.glob(os.path.join(DIR, "G*_*.npz"))):
        b = os.path.basename(f)
        if not want or any(w in (b, b[:-4], b.split("_")[0], f) for w in want): F.setdefault(b.split("_")[0], []).append(f)
    if not F: sys.exit("no scan found")
    bad = max(subprocess.run([sys.executable, "-W", "ignore", __file__, "--one", v, *q]).returncode for v, q in F.items()); print("Inside:", flush=True)
    for v, q in F.items(): subprocess.run([sys.executable, "-W", "ignore", __file__, "--in", v, *q])
    sys.exit(bad)
