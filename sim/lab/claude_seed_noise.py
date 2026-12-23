"""How much does the simulator's own randomness shake the 20 m wall score? Two aimed traces of G502 west with other random numbers differ by -36 to -40 dB under the house face at 6 to 10 m (NIGHT.md 00:03).
A second full trace was never made, so this adds made-up random noise of that size to the scan and scores again with the frozen rule (crane_far_v4). SIMULATED. Even noise is a stand-in: a real second trace loses single paths instead.
  python sim/lab/claude_seed_noise.py <aimed raw file> <level dB> <trials> <seed>"""
import sys, os, io, contextlib, tempfile, atexit, shutil; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R; f, level, trials, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
z = dict(np.load(f)); H = z["H_hollow"]; d = tempfile.mkdtemp(prefix="seednoise_"); atexit.register(shutil.rmtree, d, True); r = np.random.default_rng(seed)
def run(h, name):
    p = f"{d}/{name}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(p)); np.savez(p, **{**z, "H_hollow": h.astype(np.complex64)})
    with contextlib.redirect_stdout(io.StringIO()): q, M = V.face(p); a = V.score(q, M, ("ground", "up"))
    os.remove(p); return q, a
N = lambda: (r.standard_normal(H.shape) + 1j * r.standard_normal(H.shape)) / np.sqrt(2)
fr = z["freqs"].astype(float); w = np.blackman(len(fr)); one = np.sqrt(np.mean(np.abs(np.fft.ifft(N()[:200] * w, n=8192, axis=1)) ** 2)) / w.mean()   # range profile of noise of size 1, one antenna pair
s = 10 ** ((V.heard(f)[1] + level) / 20) / one; L = []   # the -36 to -40 dB were measured like this: per pair, before focusing, against the face
q, a = run(H, "clean"); print(f"{os.path.basename(f)} as it is: shown {a[0] / a[1]:.2f} of {a[1] * .1:.1f} m, wrong {a[2] / a[3]:.2f} of {a[3] * .1:.1f} m; noise {level:.0f} dB under the face for each pair", flush=True)
for t in range(trials):
    qn, a = run(H + s * N(), f"t{t}"); L.append((a[0] / a[1], a[2] / max(a[3], 1), a[3] * .1)); print(f"  trial {t + 1}: shown {L[-1][0]:.2f}, wrong {L[-1][1]:.2f} of {L[-1][2]:.1f} m", flush=True)
L = np.array(L); print(f"level {level:.0f} dB, {trials} trials: shown {L[:, 0].min():.2f} to {L[:, 0].max():.2f}, wrong {L[:, 1].min():.2f} to {L[:, 1].max():.2f}")
