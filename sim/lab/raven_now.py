"""Tests run 23 December from stored 20 m scans. Simulated. Modes: copy <side> | jit <side> <mm> <seed>. Scan copies live in /dev/shm and are deleted."""
import sys, os, shutil, tempfile, atexit, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
mode, side = sys.argv[1], sys.argv[2]; src = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"
tmp = tempfile.mkdtemp(prefix="raven_", dir="/dev/shm"); atexit.register(shutil.rmtree, tmp, True); name = os.path.basename(src)
with contextlib.redirect_stdout(io.StringIO()): import crane_far_v4 as V4
V = V4.V; V.S.OWN = tmp
def save(z, sub):
    os.makedirs(f"{tmp}/{sub}", exist_ok=True); p = f"{tmp}/{sub}/{name}"; np.savez(p, **z); return p
if mode == "copy":
    with contextlib.redirect_stdout(io.StringIO()): import raven_rank3 as R3, raven_remove as M
    def rand3(path, seed):
        z, X, G, A, L, f, keys = M.read(path); e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / M.C0); sel = (e >= .5) & (e <= 12.)
        op = B[:, sel] @ np.linalg.solve(B.conj().T @ B + 2. * np.eye(len(e)), B.conj().T)[sel]; R = (G / A[:, None]) @ op.T; T = np.zeros_like(G); g = np.random.default_rng(seed)
        for k in sorted(set(keys)):
            m = np.array([q == k for q in keys]); V_ = np.linalg.qr(op @ (g.normal(size=(len(f), 3)) + 1j * g.normal(size=(len(f), 3))))[0]; T[m] = R[m] @ V_.conj() @ V_.T
        z["H_hollow"] = (X - A[:, None] * T * np.exp(-2j * np.pi * f * L[:, None] / M.C0)).astype(np.complex64); return z
    gap = dict(west=2.49, front=1.82)[side]
    def level(path, label):
        with contextlib.redirect_stdout(io.StringIO()): q = V4._load(path); P = V.R.places(q)
        x = np.array([q["Az"][k, np.abs(q["v"] - gap) <= .2].max() for k in range(len(q["u"])) if not any(abs(z - gap) <= .4 for z in P[k])]); x = x[x > -900]
        print(f"{side} {label:28s}: copy at {gap} m, {len(x) * .1:.1f} m of wall-free lanes: middle lane {np.median(x):.0f} dB, loudest {x.max():.0f} dB, above -32 dB in {100 * np.mean(x > -32):.0f} %", flush=True)
    level(src, "nothing removed")
    a = save(R3.remove(src)[0], "a"); level(a, "rank3")
    level(save(M.removed(a, "mean6"), "b"), "rank3 then average")
    level(save(rand3(src, 1), "c"), "control: 3 random patterns")
else:
    mm, seed = float(sys.argv[3]), int(sys.argv[4]); z = dict(np.load(src)); P = np.round(np.r_[z["tx"], z["rx"]].astype(float), 3)
    u, inv = np.unique(P, axis=0, return_inverse=True); moved = np.r_[z["tx"], z["rx"]].astype(float) + np.random.default_rng(seed).normal(0, mm * 1e-3, u.shape)[inv.ravel()]; n = len(z["tx"])
    z["tx"], z["rx"] = moved[:n].astype(np.float32), moved[n:].astype(np.float32); p = save(z, "j") if mm else src
    with contextlib.redirect_stdout(io.StringIO()):
        q, M_ = V.face(p); both = ("ground", "up"); a = V.score(q, M_, both); m1, m2 = V.score(q, M_, both, 1.), V.score(q, M_, both, 2.5)
    print(f"{side} {mm:g} mm seed {seed}: true {a[0] * .1:.1f} of {a[1] * .1:.1f} m, false {a[2] * .1:.1f}, drawn {a[3] * .1:.1f} | walls moved 1.0/2.5 m: {m1[0] * .1:.1f}/{m2[0] * .1:.1f} m | face {'heard' if q['heard'] else 'NOT heard'}, limit {q['lim']:.1f}", flush=True)
