"""Do the copies give the same numbers as the originals for a G villa? No trace. Run in a tree of its own: python check.py <tree> <raw scan of an older villa> <villa>
focus: scan_small.py of both on one raw record (an older scan with the fields it lacks filled in, so the picture means nothing, only the equality does); scene: every mesh, the material list and the antenna places of the street walk; places: to_house of all sides"""
import os, subprocess, sys, hashlib, numpy as np
T, raw, v = sys.argv[1:4]; PY = sys.executable; O = f"{T}/data/oneside"; env = dict(os.environ, VILLA=v, HARD="1", OMP_NUM_THREADS="1")
def run(*a, **k): r = subprocess.run([PY, "-W", "ignore", *a], env=dict(env, **k), cwd=T, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]; return r.stdout
def same(a, b): A, B = np.load(a), np.load(b); assert sorted(A.files) == sorted(B.files); return all(np.array_equal(A[k], B[k], equal_nan=A[k].dtype.kind in "fc") for k in A.files)
q = dict(np.load(raw)); [q.setdefault(k, x) for k, x in dict(rays=1, ray_share="0", seams="0").items()]; q["H_hollow"] = q["H"] * np.exp(1j * np.arange(q["H"].shape[-1]) / 50); q["hollow"] = "{}"
for side in ("back", "west"):
    for d in (O, O + "/wide"): np.savez(f"{d}/walk_A_bnd_h_{side}_v{v}.npz", **q)
    run("sim/lab/scan_small.py", side); run("sim/wide/scan_small.py", side); P = f"{T}/results/oneside/around/profile"; print("focus", side, "same" if same(f"{P}/{v}_{side}.npz", f"{P}_wide/{v}_{side}.npz") else "DIFFERENT", "| hollow form", "same" if same(f"{P}_hollow/{v}_{side}.npz", f"{P}_wide_hollow/{v}_{side}.npz") else "DIFFERENT")
c = """
import sys, os, hashlib, glob, numpy as np
sys.path[:0] = %r
if %r: import use
import walk_hollow as K, around_hollow as A
print('from', os.path.relpath(K.__file__), os.path.relpath(A.__file__), file=sys.stderr)
os.environ['VILLA'] += '_check'; r = K.build('A_bnd'); xml = r[0]; h = hashlib.md5()
for f in sorted(glob.glob(os.path.dirname(xml) + '/**/*', recursive=True)):
    if os.path.isfile(f): h.update(os.path.basename(f).encode() + open(f, 'rb').read())
print(len(glob.glob(os.path.dirname(xml) + '/meshes/*')), 'meshes', h.hexdigest(), hashlib.md5(repr(sorted(r[1].items())).encode()).hexdigest(), hashlib.md5(repr(K.antennas()).encode()).hexdigest(), hashlib.md5(b''.join(A.to_house(s, [[1., 2., 3.], [4., 0., 1.]]).tobytes() for s in ('west', 'east', 'back', 'front'))).hexdigest())
"""
for w in ("-3.0", "-1.8"): a, b = (run("-c", c % (p, u), WALK_Y=w) for p, u in ((["sim", "sim/lab"], False), (["sim/wide", "sim", "sim/lab"], True))); print("scene, WALK_Y", w, "same" if a == b else "DIFFERENT", a.strip()[:60], "" if a == b else b)
if len(sys.argv) > 4: print("H villa through the copies:", run("-c", (c % (["sim/wide", "sim", "sim/lab"], True)) + "\nt = K.antennas()[0]; print(A.W, A.DEPTH, 'street walk from', t[0][0], 'to', round(max(p[0] for p in t), 2))", VILLA=sys.argv[4], WIDE="plans").strip()[-90:])
