"""Seal, card job: seven simulator checks on small shapes 22 m from the antennas. Each case is one short trace with the scan's own tracer (walk.run_window), saved, so a restart goes on.
  python3 -u sim/lab/seal_card.py          on the card      DRY=1 ... builds the scenes and runs the scoring on stand-in numbers, traces nothing
Every echo is read against a large metal plate at the same distance: a flat mirror has radar cross section pi R^2. Kill lines, written before any run:
shapes and slab: band-mean echo more than 3 dB from the textbook value; swapped antennas: differ by more than the two-seed difference (floor -40 dB); antennas moved 1 mm: band magnitude changes over 1 dB."""
import os, sys, tempfile, time
os.environ.setdefault("SPEC_TABLE", "16000000")
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, walk as W
DRY = os.environ.get("DRY") == "1"; OUT = tempfile.mkdtemp() if DRY else os.environ.get("OUT", "results/neon/seal_card"); os.makedirs(OUT, exist_ok=True)
W.COUPLING_RESIDUAL_DB = -400.          # no antenna leakage: it would sit far over these small echoes
R, Z, C = 22., 2., 299792458.; F = W.FREQS; BAND = (F >= 2.9e9) & (F <= 3.5e9); LAM = C / 3.2e9; RAYS = int(os.environ.get("NEON_RAYS", "8000000"))

def plate(s, y=R): h = s / 2; return [[(-h, y, Z - h), (h, y, Z - h), (h, y, Z + h), (-h, y, Z + h)]]
def cylinder(r=.15, L=1., n=16):
    a = np.linspace(0, 2 * np.pi, n + 1) - np.pi / 2 - np.pi / n                     # one flat face looks at the antenna
    return [[(r * np.cos(p), R + r * np.sin(p), Z - L / 2), (r * np.cos(q), R + r * np.sin(q), Z - L / 2), (r * np.cos(q), R + r * np.sin(q), Z + L / 2), (r * np.cos(p), R + r * np.sin(p), Z + L / 2)] for p, q in zip(a[:-1], a[1:])]
def sphere(r=.15, n=16, m=9, turn=True):
    """turn: a flat face looks at the antenna (m odd puts a band on the equator). turn=False, m=10: a corner looks at it, as in the run of 11:18, where no facet can mirror back"""
    P = lambda t, p: (r * np.sin(t) * np.cos(p), R + r * np.sin(t) * np.sin(p), Z + r * np.cos(t)); t = np.linspace(.01, np.pi - .01, m + 1); p = np.linspace(0, 2 * np.pi, n + 1) - (np.pi / 2 + np.pi / n if turn else 0.)
    return [[P(a, c), P(b, c), P(b, d), P(a, d)] for a, b in zip(t[:-1], t[1:]) for c, d in zip(p[:-1], p[1:])]
def trihedral(a=.3):
    u = np.ones(3) / 3 ** .5; v = np.array([0., -1., 0.]); k = np.cross(u, v); s, c = np.linalg.norm(k), u @ v; k /= s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); M = np.eye(3) + s * K + (1 - c) * K @ K
    faces = [[(0, 0, 0), (a, 0, 0), (a, a, 0), (0, a, 0)], [(0, 0, 0), (0, a, 0), (0, a, a), (0, 0, a)], [(0, 0, 0), (0, 0, a), (a, 0, a), (a, 0, 0)]]
    return [[tuple(M @ np.array(q, float) + (0, R, Z)) for q in f] for f in faces]

def scene(name, parts):
    d = os.path.join(OUT, "scene_" + name); os.makedirs(os.path.join(d, "meshes"), exist_ok=True); objs, xml = {}, ['<scene version="2.1.0">', '<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>']
    for n, (quads, mat, t) in parts.items():
        W.write_ply(os.path.join(d, "meshes", n + ".ply"), quads); objs[n] = dict(mat=mat, t=t, eps=5.24 if mat == "itu_concrete" else 1.0, axis="y", grp=None)      # the tracer's delay step needs eps and axis on something; 1.0 adds nothing
        xml.append(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>')
    p = os.path.join(d, "scene.xml"); open(p, "w").write("\n".join(xml + ["</scene>"])); return p, objs

TXT = os.path.join(OUT, "dry.txt") if DRY else os.environ.get("TXT", "results/neon/seal_card.txt"); open(TXT, "w").close()
def say(text):
    """every line goes to the screen and to the text file at once"""
    print(text, flush=True)
    with open(TXT, "a") as f: f.write(text + "\n")

def trace(name, xml, objs, tx, rx, seed):
    if DRY:
        if name in os.environ.get("DRY_EMPTY", "").split(","): raise ValueError("cannot reshape array of size 0 into shape (1,1,0)")
        return 1e-4 * np.exp(-2j * np.pi * F * 2 * R / C), 0
    W.SEED = seed; H, n = W.run_split(xml, objs, [(*tx, "a")], [(*rx, "a")], 6, RAYS); return H[0, 0], n

def echo(name, parts, tx=(-.0125, 0., Z), rx=(.0125, 0., Z), seed=42):
    """echo at every tone; all zeros when the tracer finds no path (walk.py cannot shape an empty list and raises)"""
    f = os.path.join(OUT, name + ".npy")
    if os.path.exists(f): return np.load(f)
    t0 = time.time()
    try:
        xml, objs = scene(name, parts); h, n = trace(name, xml, objs, tx, rx, seed); say(f"# {name}: {n} paths, {time.time() - t0:.0f} s")
    except ValueError as e:
        if "reshape array of size 0" not in str(e): raise
        h = np.zeros(len(F), np.complex64); say(f"# {name}: no path found by the tracer, {time.time() - t0:.0f} s")
    np.save(f, h); return h

M = lambda q, mat="itu_metal", t=.01: {"a": (q, mat, t)}
mirror = echo("mirror", M(plate(8.)))
if not np.any(mirror[BAND]): say("STOPPED: the reference plate gave no path, so no case can be scored"); sys.exit(1)
def against(h, amp):
    if not np.any(h[BAND]): return None
    got = np.mean(np.abs(h[BAND] / mirror[BAND]) ** 2); want = np.mean(np.broadcast_to(amp, F.shape)[BAND] ** 2)
    return 10 * np.log10(got / want)
def line(row, text, value, limit):
    if value is None: say(f"{row} | {text}: the tracer finds no path, the textbook echo is not zero | KILLED{' DRY' if DRY else ''}")
    else: say(f"{row} | {text}: {value:+.1f} dB (kill over {limit} dB) | {'KILLED' if abs(value) > limit else 'passed'}{' DRY' if DRY else ''}")
sig = lambda s: np.sqrt(s / (np.pi * R ** 2))
for row, name, quads, s in (("P8.8.2", "plate02", plate(.2), 4 * np.pi * .2 ** 4 / LAM ** 2), ("P8.8.3", "trihedral", trihedral(), 12 * np.pi * .3 ** 4 / LAM ** 2),
                            ("P8.8.4", "cylinder", cylinder(), 2 * np.pi * .15 * 1. ** 2 / LAM), ("P8.8.5", "sphere_face", sphere(), np.pi * .15 ** 2), ("P8.8.5", "sphere_corner", sphere(m=10, turn=False), np.pi * .15 ** 2)):
    line(row, f"{name} 22 m, traced against textbook", against(echo(name, M(quads)), sig(s)), 3)
# P8.8.7 concrete slab 0.2 m, both faces (ITU concrete, normal incidence)
eps = 5.24 - 1j * .0462 * (F / 1e9) ** .7822 / (2 * np.pi * F * 8.854e-12); n = np.sqrt(eps); r = (1 - n) / (1 + n); e = np.exp(-4j * np.pi * F * .2 * n / C)
line("P8.8.7", "0.2 m concrete slab, traced against the two-face formula", against(echo("slab", M(plate(8.), "itu_concrete", .2)), np.abs(r * (1 - e) / (1 - r ** 2 * e))), 3)
two = {"a": (plate(.6), "itu_metal", .01), "b": ([[(1., 20., 1.), (2.5, 21., 1.), (2.5, 21., 3.), (1., 20., 3.)]], "itu_concrete", .2)}
a, b = (-.2, 0., 2.), (.2, 0., 2.3); db = lambda x, y: 10 * np.log10(np.sum(np.abs(x - y) ** 2) / (np.sum(np.abs(x) ** 2) + 1e-30) + 1e-30)
h1 = echo("ab", two, a, b); h43 = echo("ab_seed43", two, a, b, 43); hba = echo("ba", two, b, a); h2 = echo("ab_1mm", two, (a[0] + .001, *a[1:]), (b[0] + .001, *b[1:]))
if all(np.any(h) for h in (h1, h43, hba)):
    seed = max(db(h1, h43), -40.); swap = db(h1, hba)
    say(f"P8.8.10 | swapped antennas differ by {swap:.0f} dB, two seeds (floor -40) {seed:.0f} dB | {'KILLED' if swap > seed else 'passed'}{' DRY' if DRY else ''}")
else: say("P8.8.10 | a trace of this pair found no path | not judged")
if np.any(h1[BAND]) and np.any(h2[BAND]):
    line("P8.8.14", "antennas moved 1 mm, band magnitude change", 10 * np.log10(np.mean(np.abs(h2[BAND]) ** 2) / np.mean(np.abs(h1[BAND]) ** 2)), 1)
else: say("P8.8.14 | a trace of this pair found no path | not judged")
say("done")
