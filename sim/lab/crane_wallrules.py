"""WALLRULES (upstairs/test_groups.md): changes to how walls are drawn, scored on far20 files. Base = frozen rule C's limit (-32 dB) and 15 cm shift. Simulated. Truth only scores. Every variant written before its run; nothing set on G503.
Counted only 1.2 m to 6.0 m behind the face; strips of 0.25 m at one and two garden depths are "not looked at" (no line, no wall). Walls of both floors.
  ... crane_wallrules.py <far20 file>      one line per variant: hits wallplaces wrong lines cutlines (metres), also kept in crane/wallrules_raw.json"""
import sys, os, json, glob, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, crane_far_c as R, crane_controls as C
from scipy.ndimage import maximum_filter1d
LO, HI, STRIP, LIM, SHIFT = 1.2, 6.0, .25, -32., .15
TMP = "/tmp/claude-1000/s/314614984985/scratchpad"; base_src, base_ns = S.src, S.ns

def build(f, box=5, together=False, pole=None):
    """rule C's maps for one file with a changed focus; returns q with A in depth-from-face order"""
    s = base_src
    def put(a, b):
        nonlocal s; assert s.count(a) == 1, a; s = s.replace(a, b)
    if box != 5: put("box = (cs[5:] - cs[:-5]) / 5.0", f"box = (cs[{box}:] - cs[:-{box}]) / {box}.0"); put("M_pow[2:nx-2,", f"M_pow[{box // 2}:nx-{box // 2},")
    if together: put("z_keys = np.round(tx[:, 2], 2) * 100 + np.round(rx[:, 2], 2)", "z_keys = 0 * tx[:, 2]")
    S.ns = dict(base_ns); exec(s, S.ns); g = f
    if pole:
        d = dict(np.load(f)); k = np.isclose(d["tx"][:, 2], pole, atol=.02) & np.isclose(d["rx"][:, 2], pole, atol=.02)
        g = f"{TMP}/pole{int(pole * 10)}_{os.path.basename(f)}"; np.savez(g, **dict(d, H_hollow=d["H_hollow"][k], tx=d["tx"][k], rx=d["rx"][k]))
    q = R.load(f) if not pole else None
    if pole:
        h, side = os.path.basename(f).split("_")[2:4]; u, v, deep, flip, A0, Az, z0, gg = S.one(g, h, side); q = dict(u=u, v=v, deep=deep, flip=flip, Az=Az); os.remove(g)
    S.ns = base_ns
    for x in glob.glob(f"{TMP}/late_*{os.path.basename(f)}"): os.remove(x)
    d = q["deep"] - q["v"] if q["flip"] else q["v"]; o = np.argsort(d); q["d"], q["A"] = d[o], q["Az"][:, o]; return q

def on_at(A, lim, run):
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); on = pk & (A > lim); band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) >= run: keep[g, j] = True
    return on & keep

def lines(A, d, lim=LIM, run=8):
    return [(int(k), float(d[j] - SHIFT)) for k, j in zip(*np.nonzero(on_at(A, lim, run)))]

def runs(M):
    out = []
    for k, p in sorted(M):
        r = next((r for r in out if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1), None)
        r.append((k, p)) if r else out.append([(k, p)])
    return out

def join(M):
    """pieces within 0.3 m of depth that touch end to end (gap of 0.3 m or less) get their gap filled"""
    r = runs(M); add = []
    for a in r:
        for b in r:
            gap = b[0][0] - a[-1][0]
            if 0 < gap <= 3 and abs(b[0][1] - a[-1][1]) <= .3: add += [(k, (a[-1][1] + b[0][1]) / 2) for k in range(a[-1][0] + 1, b[0][0])]
    return M + add

def longer(M, n):
    return M + [(k, p) for r in runs(M) for k, p in [(r[0][0] - i, r[0][1]) for i in range(1, 4)] + [(r[-1][0] + i, r[-1][1]) for i in range(1, 4)] if 0 <= k < n]

def behind(q, cut):
    """3 dB lower limit for a peak that has a drawn line at least 0.4 m in front of it in the same lane"""
    A = cut; M = lines(A, q["d"]); low = lines(A, q["d"], LIM - 3); first = {}
    for k, p in M: first[k] = min(first.get(k, 99), p)
    return M + [(k, p) for k, p in low if k in first and p >= first[k] + .4 and (k, p) not in M]

def delay(M):
    """0.1 m shallower for every line standing in front in the same lane"""
    by = {}
    for k, p in M: by.setdefault(k, []).append(p)
    return [(k, p - .1 * sum(z < p - .3 for z in by[k])) for k, p in M]

def variants(f):
    base = build(f); b1, b3, co = build(f, box=1), build(f, box=3), build(f, together=True); p23, p28 = build(f, pole=2.3), build(f, pole=2.8)
    h, side = os.path.basename(f).split("_")[2:4]; W = S.walls_of(h, side) + S.walls_of(h, side, True)
    import villa as V
    face = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); n = len(base["u"])
    win = [any(a <= x <= b for a, b, *_ in face.get("windows", [])) for x in base["u"]]
    def agree(cuts):
        M, N = lines(cuts(p23), p23["d"]), {}
        for k, p in lines(cuts(p28), p28["d"]): N.setdefault(k, []).append(p)
        return [(k, p) for k, p in M if any(abs(p - r) <= .1 for r in N.get(k, []))]
    V_ = dict(
        base=lambda c: lines(c(base), base["d"]),
        run04=lambda c: lines(c(base), base["d"], run=4), run12=lambda c: lines(c(base), base["d"], run=12),
        box1=lambda c: lines(c(b1), b1["d"]), box3=lambda c: lines(c(b3), b3["d"]), phase_rows=lambda c: lines(c(co), co["d"]),
        both_poles=agree, join=lambda c: join(lines(c(base), base["d"])), longer_ends=lambda c: longer(lines(c(base), base["d"]), n),
        windows_masked=lambda c: [(k, p) for k, p in lines(c(base), base["d"]) if not win[k]],
        full_length_dropped=lambda c: [x for r in runs(lines(c(base), base["d"])) if len(r) < 90 for x in r],
        behind_3db=lambda c: behind(base, c(base)), delay_per_wall=lambda c: delay(lines(c(base), base["d"])))
    return base, W, V_

if __name__ == "__main__":
    f = sys.argv[1]; base, W, V_ = variants(f); gap = float(np.load(f)["dist"]) - 20.
    seen = lambda z: LO <= z < HI and min(abs(z - gap), abs(z - 2 * gap)) > STRIP
    P = R.places(dict(base, W=W))
    def cutter(q):
        c = np.zeros(q["A"].shape, bool)
        for w in W: c |= ((q["u"] > w["a"]) & (q["u"] < w["b"]))[:, None] & (np.abs(q["d"] - (q["deep"] - w["at"] if q["flip"] else w["at"])) <= .4)[None, :]
        return c
    # truth places as depth from the face that was looked at
    D = [[(base["deep"] - z if base["flip"] else z) for z in m] for m in P]
    out = {}
    for name, fn in V_.items():
        M = sorted({(k, round(p, 3)) for k, p in fn(lambda q: q["A"]) if seen(p)}); got = {}
        for k, p in M: got.setdefault(k, []).append(p)
        hit = sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(D) for z in m if seen(z)); tot = sum(seen(z) for m in D for z in m)
        wrong = sum(not any(abs(z - p) <= .3 for z in D[k]) for k, p in M)
        cut = len({(k, round(p, 3)) for k, p in fn(lambda q: np.where(cutter(q), -999., q["A"])) if seen(p)})
        out[name] = [hit * .1, tot * .1, wrong * .1, len(M) * .1, cut * .1]
        print(f"{name:20s} shown {hit / max(tot, 1):.2f} of {tot * .1:.1f} m | wrong {wrong / max(len(M), 1):.2f} of {len(M) * .1:.1f} m | walls cut {cut * .1:.1f} m", flush=True)
    p = "docs/debate/agents/crane/wallrules_raw.json"; J = json.load(open(p)) if os.path.exists(p) else {}; J[os.path.basename(f)] = out; json.dump(J, open(p, "w"))
