"""The picture of a wall line focused over 4, 8 and 12 m of walk, then level along it: doorway against the wall beside it. Simulated. Truth only scores and places the wall in the door table.
For a place p = (x, depth, antenna height): every same-height pair with its midpoint within the stretch, the range profile read at the true path sender - p - receiver (house wall lateness as in the focus code,
house front delay taken out as in rule C), turned to phase, added with soft ends (Tukey 0.5). The same pairs at the file's own height only. Sum first: sim/lab/crane_focus_sum.py.
  python sim/lab/crane_focus.py <scan file> [<scan file> ...]      all files must be of the front or back side; works for both bands"""
import os, sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np, crane_far_v4 as F, crane_door_low as D
V, R = F.V, F.R; C = 299792458.; LS = (.45, 4., 8., 12.); DROP = 6.

def tukey(u): a = np.abs(u) * 2; return np.where(a > 1, 0, np.where(a < .5, 1, .5 + .5 * np.cos(2 * np.pi * (a - .5))))

class Scan:
    def __init__(s, f):
        h, side = os.path.basename(f).split("_")[2:4]; assert side in ("front", "back"); s.h, s.side, s.name = h, side, os.path.basename(f)
        q = np.load(f); H = q["H_hollow"].astype(complex); tx, rx, fr = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float); s.f0 = fr[0]; s.lf = fr[-1] < 2e9
        s.W = R.S.walls_of(h, side) + R.S.walls_of(h, side, True); import villa; s.V = villa
        s.deep = float(villa.OUT["depth"]); s.gap = float(q["dist"]) - 20.; s.a = float(q["dist"]) + R.S.face_delay(f)
        n = 1 << int(np.ceil(np.log2(len(fr) * 16))); win = np.blackman(len(fr)); s.P = np.fft.ifft(H * win / win.mean(), n=n, axis=1); s.n, s.dL = n, C / (n * (fr[1] - fr[0]))
        s.tx, s.rx, s.xm = tx, rx, (tx[:, 0] + rx[:, 0]) / 2; s.eps = villa.HB_EPS * villa.EPSF.get("out", 1.); s.t = villa.EXT_T
        s.rows = sorted(set(np.round(tx[:, 2], 2).tolist()))
    def depth(s, at): return s.deep - at if s.side == "back" else at      # metres in from the scanned face
    def level(s, z, x, depths, Ls=LS):
        """power-free amplitude (len(depths), len(LS)) at place x along the wall, antenna height z"""
        row = (np.round(s.tx[:, 2], 2) == z) & (np.round(s.rx[:, 2], 2) == z); out = np.zeros((len(depths), len(Ls)))
        for j, L in enumerate(Ls):
            k = np.flatnonzero(row & (np.abs(s.xm - x) <= L / 2 + 1e-9))
            if not len(k): continue
            w = tukey((s.xm[k] - x) / L) if L > 1 else np.ones(len(k)); y = s.a + np.asarray(depths)[None, :]
            d1 = np.sqrt((s.tx[k, 0] - x)[:, None] ** 2 + y ** 2); d2 = np.sqrt((s.rx[k, 0] - x)[:, None] ** 2 + y ** 2); cos = y / d1
            path = d1 + d2 + 2 * s.t * (np.sqrt(np.maximum(s.eps - 1 + cos ** 2, .1)) - cos); at = (path / s.dL) % s.n; i = at.astype(int); u = at - i; kk = k[:, None]
            v = (1 - u) * s.P[kk, i % s.n] + u * s.P[kk, (i + 1) % s.n]
            out[:, j] = np.abs((w[:, None] * v * np.exp(2j * np.pi * s.f0 * path / C)).sum(0)) / w.sum()
        return out

def doors(s):
    """[(wall, start, floor, open or shut, row, drops per stretch)]: the floor the row's height belongs to; other walls of that floor behind are set aside"""
    out = []; boxes = {}
    for x in s.V.FURNITURE:
        if x["name"].startswith("door_"): boxes.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
    u = np.arange(.5, 14.5, .1)
    for z in s.rows:
        up = z > 3.5; W = [w for w in s.W if (w["z"][0] > 3) == up]; q = dict(W=W)
        for w in W:
            D_ = s.depth(w["at"])
            if V.unseen_depth(dict(gap=s.gap), D_) or not w["doors"]: continue
            lanes = [x for x in u if w["a"] < x < w["b"] and not D.other_wall(q, w, x)]
            if not lanes: continue
            depths = D_ + np.arange(-.05, .36, .02); L = np.array([s.level(z, x, depths) for x in lanes])      # (lane, depth, stretch)
            for a, b in w["doors"]:
                door = [i for i, x in enumerate(lanes) if a + .15 <= x <= b - .15]; beside = [i for i, x in enumerate(lanes) if not any(c - .15 <= x <= e + .15 for c, e in w["doors"]) and a - 1.2 <= x <= b + 1.2]
                if len(door) < 3 or len(beside) < 3: continue
                drop = []
                for j in range(len(LS)):
                    k = int(np.median(L[beside, :, j], 0).argmax())      # the depth where the wall beside is loudest
                    drop.append(20 * np.log10((np.median(L[beside, k, j]) + 1e-30) / (np.median(L[door, k, j]) + 1e-30)))
                shut = any(l[0] < (a + b) / 2 < l[1] for l in boxes.get(w["name"], []))
                out.append((w["name"], a, "upstairs" if up else "ground", "shut" if shut else "open", z, drop))
    return out

CL = (.45, 8.); LF_LIMITS = (-19.0, -12.6)      # low band: the primary limit of NIGHT.md 12:22 with the garden gap strip g +- 0.40 m, and -12.6 as a second print

def lines_of(s, f, lim=None):
    with contextlib.redirect_stdout(io.StringIO()):
        R.S.B_SHIFT = .209 if s.lf else .15; V.T.STRIP = .40 if s.lf else .25
        if s.lf: q = F._load(f); q["lim"] = lim
        else: q = R.load(f)
        M = [(k, p) for k, p in R.lines(q, "C", q["lim"]) if not V.unseen_depth(q, V.from_face(q, p))] if V.heard(f)[0] else []
    return q, M

def filled(u, M):
    """places of the stretches missing between two drawn wall ends that line up (depth within 0.15 m), 0.5 to 2.0 m apart"""
    have = {}
    for k, p in M: have.setdefault(k, []).append(p)
    out = {}
    for k, p in M:
        for n in range(2, 22):      # next drawn lane at this depth
            if any(abs(r - p) <= .15 for r in have.get(k + n, [])):
                r = min(have[k + n], key=lambda r: abs(r - p))
                if .5 <= (n - 1) * .1 <= 2.0:
                    for i in range(1, n): out[k + i, round(float(p + (r - p) * i / n), 2)] = 1
                break
            if any(abs(r - p) <= .15 for r in have.get(k + n - 1, [])) and n > 2: break
    return [x for x in out if not any(abs(r - x[1]) <= .15 for r in have.get(x[0], []))]

def calls(s, f, lim=None):
    """blind: a place (drawn by rule C, or filled in between two lined-up ends) DROP dB or more under the middle focused level of the DRAWN places within 1.5 m"""
    q, M = lines_of(s, f, lim); u = q["u"]; cache = {}; new = filled(u, M)
    def lev(z, k, p):
        if (z, k, p) not in cache: cache[z, k, p] = s.level(z, u[k], s.depth(p) + np.arange(.05, .26, .02), CL).max(0)
        return cache[z, k, p]
    def door(z, k, p):
        for w in s.W:
            if (w["z"][0] > 3) == (z > 3.5) and abs(w["at"] - p) <= .3 and w["a"] < u[k] < w["b"]:
                for c, e in w["doors"]:
                    if c <= u[k] <= e: return w["name"], round(c, 1), z
    rows = []      # (dips per stretch, doorway or None, filled in?)
    for z in s.rows:
        for k, p, add in [(k, p, False) for k, p in M] + [(k, p, True) for k, p in new]:
            near = [j for j, r in M if abs(u[j] - u[k]) <= 1.5 and abs(r - p) <= .15 and j % 2 == 0]
            if len(near) < 3: continue
            mid = np.median([lev(z, j, p) for j in near], 0); rows.append((20 * np.log10((mid + 1e-30) / (lev(z, k, p) + 1e-30)), door(z, k, p), add))
    holes = {(w["name"], round(c, 1), z) for z in s.rows for w in s.W if (w["z"][0] > 3) == (z > 3.5) and not V.unseen_depth(dict(gap=s.gap), s.depth(w["at"])) for c, e in w["doors"] if e > u[0] and c < u[-1]}
    return len(M), len(new), rows, holes

def report(s, f, lim=None):
    nm, nf, rows, holes = calls(s, f, lim)
    print(f"   rule C lines{'' if lim is None else f' (limit {lim:.1f} dB)'}: {nm * .1:.1f} m drawn, {nf * .1:.1f} m filled in between ends; {len(holes)} true doorways (row by row)")
    if not rows: return
    for name, pick in (("drawn places only (before)", [r for r in rows if not r[2]]), ("drawn and filled in", rows)):
        N = sum(r[0][1] >= DROP for r in pick)
        for j, L in enumerate(CL):
            c = [r for r in pick if r[0][j] >= DROP]; top = sorted(pick, key=lambda r: -r[0][j])[:N]; found = {r[1] for r in c if r[1] in holes}
            print(f"      {name:26s} {L:g} m walk: {len(c):3d} calls at {DROP:.0f} dB, {sum(r[1] is not None for r in c) / max(len(c), 1):.2f} in a doorway, {len(holes) - len(found)} of {len(holes)} whole doorways missed | strongest {N} dips (equal count): {sum(r[1] is not None for r in top) / max(N, 1):.2f} in a doorway | chance {np.mean([r[1] is not None for r in pick]):.2f}")

if __name__ == "__main__":
    all_ = []
    for f in sys.argv[1:]:
        s = Scan(f); print(f"== {s.name}: rows {'/'.join(f'{z:.2f}' for z in s.rows)} m, {'LOW BAND' if s.lf else '1.6-4.8 GHz'}, garden gap {s.gap:.2f} m")
        for n, a, fl, t, z, d in doors(s):
            print(f"   {n:12s} at x {a:4.1f} {t:4s} {fl:8s} row {z:.2f}: " + " | ".join(f"{L:g} m {x:+5.1f}" for L, x in zip(LS, d)) + " dB"); all_.append((s.lf, fl, t, z, d))
        sys.stdout.flush()
        for lim in (LF_LIMITS if s.lf else (None,)): report(s, f, lim)
    for lf, fl, z in sorted({(x[0], x[1], x[3]) for x in all_}):
        for t in ("open", "shut"):
            d = np.array([x[4] for x in all_ if (x[0], x[1], x[3], x[2]) == (lf, fl, z, t)])
            if len(d): need = 5 if lf else 6; print(f"{'LOW BAND ' if lf else ''}{fl} {t} doorways, row {z:.2f} m, {len(d)} views: " + " | ".join(f"{L:g} m stretch {int((d[:, j] >= need).sum())} at {need} dB+, median {np.median(d[:, j]):+.1f}" for j, L in enumerate(LS)))
