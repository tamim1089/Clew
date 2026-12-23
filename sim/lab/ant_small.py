"""Ant, card job: small scenes at the 20 m stand, one object (or one pair) each. SIMULATED. Built on seal_card.py: walk.run_window, one saved file per trace.
  python3 -u sim/lab/ant_small.py          on the card      DRY=1 ... builds every scene and runs the scoring on stand-in numbers, traces nothing
Coordinates as in the scans: house face at y = 0, x 0..15, antennas at y = -22.1 (garden wall 2 m in front of the face). One row pair per case (2.3/2.8 m unless said), 81 stops 0.1 m apart
over x 3.5..11.5, sender and receiver 5 cm apart. Level = focused echo (Hann over frequency and stops) against the peak of the blank wall's own echo (case FACE).
Walls are even concrete slabs, one surface each: NOT hollow block, so ringing inside a block and two faces of one wall cannot appear.
Dropped: P4.3.17 (one surface per wall, two lines cannot appear by construction).

PASS LINES, written before any run, word for word from the rows. Not to be changed.
P2.4.19+: "a peak within 0.2 m of the calculated depth and at least 10 dB over the run without ground means the guess is right." (coordinator, 14:07; over -44.6 dB, 1.13 m for 3.58 m, 0.83 m for 3.06 m)
P2.4.19 "pass: nothing over -32 dB at 1.2 m or more behind it."
P1.8.16 "focus a far scan of the outer wall alone and read its level at the inner wall depths."  (levels only; block ringing is not in this trace)
P2.3.10 "pass: nothing over -32 dB at 1.2 m or more."
P2.1.2  "pass: under -32 dB inside the house outside the blanked strip."
P2.2.18 "pass: no line drawn from it."
P2.3.18 "Test: trace one corner with no inside."  (levels only)
P5.1.16 "pass: no line drawn from the curtain."
P5.7.28 "Test: the same room with and without a carpet from the 20 m stand."  (levels only)
P5.9.1  "Test: a 20 m scan with an open metal frame, with and without it."  (levels only)
P5.9.5  "Pass: a mark over the draw limit at its edge."
P5.3.5  "pass: doorway mark changes by 3 dB or more."
P11.2.10 "Test: trace a person at 0.1 and 1 m behind a cabinet."  (levels only)
P5.8.4  "Pass: the echo changes by 3 dB or more at some street place."
Draw limit -32 dB. Flat pieces that are small come out far too strong in this tracer (a 0.2 m plate by 25.9 dB at 22 m): where that helps a pass, a pass is not counted.
Two looks are compared by level only, never subtracted (two traces find other paths)."""
import os, sys, tempfile, time
os.environ.setdefault("SPEC_TABLE", "4000000"); os.environ.setdefault("MAX_PATHS", "200000"); os.environ.setdefault("TX_PER_TRACE", "16")
os.environ.setdefault("AIM", "0.9"); os.environ.setdefault("AIM_M", "3"); os.environ.setdefault("VILLA", "G502")          # the villa only sets the window the rays are aimed at (0..15 m)
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, walk as W, villa as V
import aim_rays
aim_rays.TOP = 9.5                                   # the roof edge stands 8 m up
DRY = os.environ.get("DRY") == "1"; OUT = tempfile.mkdtemp() if DRY else os.environ.get("OUT", "results/neon/ant_small"); os.makedirs(OUT, exist_ok=True)
W.COUPLING_RESIDUAL_DB = -400.
F = W.FREQS; C = 299792458.; R = 22.1; RAYS = int(os.environ.get("NEON_RAYS", "1000000"))
XS = np.round(np.arange(3.5, 11.55, .1), 2); LOW, HIGH = (2.81, 3.31), (3.33, 3.83)
V.CUSTOM.update(curtain=(2.0, 0.0, .002), carpet=(2.0, 0.02, .01))
TXT = os.path.join(OUT, "dry.txt") if DRY else os.environ.get("TXT", "results/neon/ant_small.txt"); open(TXT, "a").close()
def say(text):
    print(text, flush=True)
    with open(TXT, "a") as f: f.write(text + "\n")

# ---- shapes: a part is (list of quads, material, thickness)
def wx(x0, x1, y, z0, z1): return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]        # wall along x, faces the street
def wy(x, y0, y1, z0, z1): return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
def flat(x0, x1, y0, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
def box(x0, x1, y0, y1, z0, z1): return [wx(x0, x1, y0, z0, z1), wx(x0, x1, y1, z0, z1), wy(x0, y0, y1, z0, z1), wy(x1, y0, y1, z0, z1), flat(x0, x1, y0, y1, z0), flat(x0, x1, y0, y1, z1)]
def con(q): return (q, "itu_concrete", .2)
def met(q): return (q, "itu_metal", .01)
face = {"face": con([wx(0, 15, 0, 0, 6)])}
ground = {"ground": ([flat(-5, 20, -30, 14, 0)], "itu_medium_dry_ground", 1.0)}
door = {"face": con([wx(0, 7, 0, 0, 3), wx(8, 15, 0, 0, 3), wx(7, 8, 0, 2.1, 3)]), "back": con([wx(0, 15, 4, 0, 3)]), **ground}
frame = {"frame": met([wx(7.0, 7.05, -.01, 0, 2.1), wx(7.95, 8.0, -.01, 0, 2.1), wx(7.0, 8.0, -.01, 2.05, 2.1)])}
room = {"face": con([wx(0, 15, 0, 0, 3)]), "back": con([wx(0, 15, 4, 0, 3)]), **ground}
leg = lambda x, y, h: box(x - .0125, x + .0125, y - .0125, y + .0125, 0, h)
chair = {"frame": met(sum([leg(x, y, .9) for x in (7.25, 7.75) for y in (1.5, 1.95)], []) + [wx(7.25, 7.75, 1.5, .44, .465), wx(7.25, 7.75, 1.95, .44, .465), wx(7.25, 7.75, 1.95, .87, .9)])}
def person(y): return {"person": (box(7.3, 7.7, y, y + .25, .0, 1.7), "human", .25)}
cab = {"cab": met(box(7.1, 7.9, 0, .5, 0, 1.8)), **ground}
table = {"table": ([flat(6.9, 8.1, 3.0, 3.8, .75), wx(6.9, 8.1, 3.0, .71, .75)], "itu_wood", .04), **ground}

def scene(name, parts):
    d = os.path.join(OUT, "scene_" + name); os.makedirs(os.path.join(d, "meshes"), exist_ok=True); objs, xml = {}, ['<scene version="2.1.0">', '<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>']
    for n, (quads, mat, t) in parts.items():
        W.write_ply(os.path.join(d, "meshes", n + ".ply"), quads); axis = "x" if all(len({p[0] for p in q}) == 1 for q in quads) else "y"
        objs[n] = dict(mat=mat, t=t, eps=5.24 if mat == "itu_concrete" else 1.0, axis=axis, grp=None)
        xml.append(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>')
    p = os.path.join(d, "scene.xml"); open(p, "w").write("\n".join(xml + ["</scene>"])); return p, objs

def look(name, parts, rows):
    """-> (sender places, receiver places, H[rx, tx, tone]); saved, so a restart goes on"""
    tx = [(x - .025, -R, z, "a") for z in rows for x in XS]; rx = [(x + .025, -R, z, "a") for z in rows for x in XS]
    f = os.path.join(OUT, name + ".npz"); t0 = time.time()
    T, Rx = np.array([p[:3] for p in tx], float), np.array([p[:3] for p in rx], float)
    if os.path.exists(f):
        q = np.load(f); H = np.zeros((len(rx), len(tx), len(F)), np.complex64); H[q["i"], q["j"]] = q["h"]; return T, Rx, H
    xml, objs = scene(name, parts)
    if DRY:
        p = np.array([7.5, 0, rows[0]])
        H = np.zeros((len(rx), len(tx), len(F)), np.complex64); i = np.arange(len(tx)); tau = (np.linalg.norm(T - p, axis=1) + np.linalg.norm(Rx - p, axis=1)) / C
        H[i, i] = 1e-4 * np.exp(-2j * np.pi * np.outer(tau, F)); n = 0
    else:
        W.SEED = 42
        try: H, n = W.run_split(xml, objs, tx, rx, 6, RAYS)
        except ValueError as e:
            if "reshape array of size 0" not in str(e): raise
            H, n = np.zeros((len(rx), len(tx), len(F)), np.complex64), 0
    i, j = np.nonzero(np.abs(H).sum(-1)); np.savez(f, i=i, j=j, h=H[i, j].astype(np.complex64)); say(f"# {name}: {n} paths, {time.time() - t0:.0f} s")
    return T, Rx, H

DEPTH = np.arange(-.3, 9.01, .03); PX = np.round(np.arange(.0, 15.01, .1), 2)
def focus(T, Rx, H, rows):
    """|echo| at every (place along the wall, depth behind the face), both rows together, at the middle row height"""
    i, j = np.nonzero(np.abs(H).sum(-1)); img = np.zeros((len(PX), len(DEPTH)), complex)
    if not len(i): return np.abs(img)
    N = 16384; df = F[1] - F[0]; w = np.hanning(len(F)); taper = np.sin(np.pi * ((T[j, 0] + Rx[i, 0]) / 2 - XS[0] + .1) / (XS[-1] - XS[0] + .2)) ** 2
    g = np.fft.ifft(H[i, j] * w, N, axis=1) * N; z = float(np.mean(rows)); grid = np.arange(N + 1) / N
    for k in range(len(i)):
        t, r = T[j[k]], Rx[i[k]]; gk = np.r_[g[k], g[k][:1]]
        d = lambda p: np.sqrt((PX[:, None] - p[0]) ** 2 + (DEPTH[None] - p[1]) ** 2 + (z - p[2]) ** 2)
        tau = (d(t) + d(r)) / C; u = (tau * df) % 1
        img += taper[k] * (np.interp(u, grid, gk.real) + 1j * np.interp(u, grid, gk.imag)) * np.exp(2j * np.pi * F[0] * tau)
    return np.abs(img)

REF = {}
def run(name, parts, rows):
    T, Rx, H = look(name, parts, rows); img = focus(T, Rx, H, rows)
    if name.startswith("FACE"):
        m = np.abs(DEPTH) <= .15; REF[rows] = img[(PX >= 5) & (PX <= 10)][:, m].max() or 1.0
    return 20 * np.log10(img / REF[rows] + 1e-12), (T, Rx, H)
def top(db, d0, d1, x0=3.5, x1=11.5, skip=None):
    """loudest level and its depth and place in a window"""
    md = (DEPTH >= d0 - 1e-9) & (DEPTH <= d1 + 1e-9)
    if skip: md &= np.abs(DEPTH - skip) >= .25
    mx = (PX >= x0 - 1e-9) & (PX <= x1 + 1e-9); a = db[mx][:, md]; i, j = np.unravel_index(a.argmax(), a.shape); return a[i, j], DEPTH[md][j], PX[mx][i]
def line(row, text, verdict): say(f"{row} | {text} | {verdict}{' DRY' if DRY else ''}")

# ---- 1: the blank wall, 15 x 6 m, with and without ground, two heights
for rows, calc in ((HIGH, 1.13), (LOW, .83)):
    n = f"z{np.mean(rows):.2f}"
    a, _ = run(f"FACE_ground_{n}", {**face, **ground}, rows); REF_ground = REF[rows]
    b, _ = run(f"bare_{n}", face, rows)
    pa, pb = top(a, calc - .2, calc + .2), top(b, calc - .2, calc + .2); md = (DEPTH >= .6) & (DEPTH <= 2.0); col = a[(PX >= 3.5) & (PX <= 11.5)][:, md].max(0); k = int(col.argmax()); tops = [DEPTH[md][q] for q in range(1, len(col) - 1) if col[q] >= col[q - 1] and col[q] > col[q + 1]]; peak = any(abs(d - calc) <= .2 for d in tops)
    say(f"# {n}: 0.6..2.0 m with ground " + " ".join(f"{d:.2f}:{v:.0f}" for d, v in zip(DEPTH[md][::3], col[::3])) + f" | without ground at {calc} m {pb[0]:.1f} dB")
    line("P2.4.19+", f"rows {rows[0]}/{rows[1]}, wall with ground at {calc} m: {pa[0]:.1f} dB at {pa[1]:.2f} m, without ground {pb[0]:.1f}, loudest 0.6..2.0 m at {DEPTH[md][k]:.2f} m", "guess RIGHT" if peak and pa[0] > -44.6 and pa[0] - pb[0] >= 10 else "guess not shown")
    for tag, m in (("with ground", a), ("without ground", b)):
        v = top(m, 1.2, 9.0); line("P2.4.19", f"{tag}, rows {rows[0]}/{rows[1]}: loudest 1.2 m or more behind {v[0]:.1f} dB at {v[1]:.2f} m", "pass" if v[0] <= -32 else "not passed")
        line("P1.8.16", f"{tag}, rows {rows[0]}/{rows[1]}: at 2, 4, 6, 8 m " + " ".join(f"{top(m, d - .2, d + .2)[0]:.0f}" for d in (2, 4, 6, 8)) + " dB (no block ringing in this trace)", "read")

# the rest: rows 2.3 and 2.8 m, against the blank wall with ground seen from the same rows
rows = (2.3, 2.8)
run("FACE_ground_z2.55", {**face, **ground}, rows)
def go(name, parts): return run(name, parts, rows)

m, _ = go("roof", {"roof": con([flat(0, 15, 0, 3, 8.0), flat(0, 15, 0, 3, 8.2), wx(0, 15, 0, 8.0, 8.2)]), **ground}); v = top(m, 1.2, 9.0)
line("P2.3.10", f"roof edge alone, 8 m up: loudest at 1.2 m or more {v[0]:.1f} dB at {v[1]:.2f} m", "pass" if v[0] <= -32 else "not passed")
m, _ = go("gwall", {"gw": con([wx(0, 15, -2, 0, 2), flat(0, 15, -2, -1.8, 2)]), **ground}); v = top(m, .25, 9.0, skip=2.0)
line("P2.1.2", f"garden wall alone: loudest inside outside 1.75..2.25 m {v[0]:.1f} dB at {v[1]:.2f} m", "pass" if v[0] <= -32 else "not passed")
m, _ = go("gwall_face", {**face, "gw": con([wx(0, 15, -2, 0, 2), flat(0, 15, -2, -1.8, 2)]), **ground}); v = top(m, 1.2, 9.0, skip=2.0)
line("P2.1.2", f"the same with the house face: loudest at 1.2 m or more outside the strip {v[0]:.1f} dB at {v[1]:.2f} m", "read")
cat = box(7.3, 7.7, -2.0, -1.8, 2.0, 2.25)
m, _ = go("cat", {**face, "cat": (cat, "human", .2), **ground}); base, _ = go("cat_none", {**face, **ground}); v, v0 = top(m, 1.2, 9.0), top(base, 1.2, 9.0); c = top(m, 1.62, 2.02, 6.5, 8.5); c0 = top(base, 1.62, 2.02, 6.5, 8.5)
line("P2.2.18", f"cat at wall-top height with the face: at 1.82 m {c[0]:.1f} dB (no cat {c0[0]:.1f}), loudest 1.2 m+ {v[0]:.1f} (no cat {v0[0]:.1f})", "pass" if c[0] <= -32 else "not passed here, echo may be too strong: stays test")
m, _ = go("corner", {"f": con([wx(0, 7.5, 0, 0, 3)]), "s": con([wy(3.5, 0, 9, 0, 3)]), **ground}); v, w = top(m, 6.0, 6.4, 3.5, 5.5), top(m, 7.8, 8.4, 3.5, 5.5)
line("P2.3.18", f"one corner at x 3.5 m: end lanes at 6.2 m {v[0]:.1f} dB, at 8.0 m {w[0]:.1f} dB", "over draw limit" if max(v[0], w[0]) > -32 else "under draw limit")
m0, _ = go("door", door); m, _ = go("door_curtain", {**door, "cur": ([wx(7, 8, .02, 0, 2.1)], "curtain", .002)}); mf, _ = go("door_frame", {**door, **frame})
a0, a1, a2 = (top(x, -.15, .3, 7.1, 7.9)[0] for x in (m0, m, mf))
line("P5.1.16", f"doorway place at the face: open {a0:.1f} dB, with curtain {a1:.1f} dB", "pass" if a1 <= -32 else "not passed")
line("P5.3.5", f"doorway place: without frame {a0:.1f} dB, with 5 cm steel frame {a2:.1f} dB (change {a2 - a0:+.1f})", "fails" if abs(a2 - a0) < 3 else "change 3 dB or more, but small metal is too strong here: stays test")
r0, _ = go("room", room); rc, _ = go("room_carpet", {**room, "rug": ([flat(5, 10, .5, 3.5, .02)], "carpet", .01)}); rf, _ = go("room_frame", {**room, **chair})
md = (DEPTH >= 1.2) & (DEPTH <= 6); mx = (PX >= 3.5) & (PX <= 11.5)
loud = np.maximum(r0, rc)[mx][:, md] > -32; diff = np.abs(rc - r0)[mx][:, md]
line("P5.7.28", f"room without and with carpet, cells over -32 dB at 1.2..6 m: {int(loud.sum())}, largest change in them {diff[loud].max() if loud.any() else 0:.1f} dB", "read")
p0, p1 = top(r0, 1.3, 2.1, 7.0, 8.0)[0], top(rf, 1.3, 2.1, 7.0, 8.0)[0]
line("P5.9.1", f"open metal chair frame 1.5 m inside: its place {p1:.1f} dB, without it {p0:.1f} dB (small metal comes out too strong)", "not seen even so" if p1 <= -32 else "stays test")
m, _ = go("table", table); v = top(m, 2.8, 4.0, 6.7, 8.3)
line("P5.9.5", f"wooden table alone, top edge 3 m inside: {v[0]:.1f} dB at {v[1]:.2f} m (small flat: too strong)", "fails" if v[0] <= -32 else "over the limit but the fault helps: stays test")
c0, _ = go("cab", cab); c1, _ = go("cab_p01", {**cab, **person(.6)}); c2, _ = go("cab_p1", {**cab, **person(1.5)})
for d, mp, y in ((.1, c1, .6), (1.0, c2, 1.5)):
    a, b = top(mp, y - .2, y + .2, 7.0, 8.0)[0], top(c0, y - .2, y + .2, 7.0, 8.0)[0]
    line("P11.2.10", f"person {d} m behind a metal cabinet: at the person's place {a:.1f} dB, cabinet alone {b:.1f} dB", "stands out by 3 dB" if a - b >= 3 else "does not stand out")
_, (T, Rx, H6) = go("box06", {"box": ([*box(7.2, 7.8, 4.9, 5.5, 0, 1.0)], "itu_chipboard", .02), **ground}); _, (_, _, H12) = go("box12", {"box": (box(7.2, 7.8, 4.9, 6.1, 0, 1.0), "itu_chipboard", .02), **ground})
i = np.arange(len(T)); e12 = (np.abs(H12[i, i]) ** 2).mean(-1)
e6 = (np.abs(H6[i, i]) ** 2).mean(-1); heard = (e6 > 0) | (e12 > 0); d = np.abs(10 * np.log10((e12[heard] + 1e-30) / (e6[heard] + 1e-30))) if heard.any() else np.zeros(1)
line("P5.8.4", f"box 0.6 against 1.2 m deep at 27 m: street places hearing either {int(heard.sum())} of {len(T)}, largest change {d.max():.1f} dB, places changing 3 dB or more {int((d >= 3).sum())}", "pass" if (d >= 3).any() else "not passed")
say("done")
