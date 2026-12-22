"""FROZEN. Takes the 3 strongest patterns over places out of a 20 m scan (0.25 to 6 m behind the face), then scores with Crane's rule C through crane_far_v3.py. Simulated. Truth only scores.
  python sim/lab/raven_rank3.py <far20 scan> [<more faces of the same house>]     (one face per slot.sh call keeps inside 90 s)
Fixed: rank 3; 0.25 to 6 m; groups = both antenna heights and pair spacing (5 cm), a group with under 10 good pairs is left alone; limits -32 dB (main) and -40 dB (second).
Headline = whole picture, all inner walls of both floors, Crane's unseen garden strips left out of wrong. "under 6 m" is printed beside it and does not decide.
Pass line per house (faces summed, -32 dB): false metres at most half, true metres at least 95 %. A house with under 0.5 m false before cannot show a halving and counts as not passed.
Grey strips: 0.25 to 1.5 m, and every depth where what was taken off is -40 dB or stronger against the face (middle over places)."""
import sys, os, json, hashlib, tempfile, shutil, atexit; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
assert hashlib.sha256(open("sim/lab/crane_far_v3.py", "rb").read()).hexdigest()[:16] == "1023978666c31ec9"
import crane_far_v3 as V
C0 = 299792458.0; LIMITS = (-32., -40.); OUT = "docs/debate/agents/raven"

def face_delay(X, tx, rx, f, a):
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; dL = C0 / (n * (f[1] - f[0])); P = np.abs(np.fft.ifft(X[c] * np.blackman(len(f)), n=n, axis=1))
    L0 = np.sqrt((rx[c, 0] - tx[c, 0])**2 + (rx[c, 2] - tx[c, 2])**2 + (2 * a)**2); off = np.arange(-.9, .9, .01); at = ((L0[:, None] + off[None, :]) / dL) % n; i = at.astype(int); w = at - i
    return float(np.median(off[((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)).argmax(1)])) / 2

def remove(path):
    """-> (scan with the patterns taken out, grey strips in m behind the face)"""
    z = dict(np.load(path)); X = z["H_hollow"].astype(complex); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float); a = float(z["dist"])
    across = np.abs(rx[:, :2] - tx[:, :2]).max(1); L = np.sqrt(across**2 + (rx[:, 2] - tx[:, 2])**2 + (2 * a)**2) + 2 * face_delay(X, tx, rx, f, a)
    G = X * np.exp(2j * np.pi * f * L[:, None] / C0); w = np.blackman(len(f)); A = (G * w).sum(1) / w.sum(); good = np.abs(A) > .5 * np.median(np.abs(A))
    keys = [(round(float(p), 1), round(float(q), 1), int(round(float(s) / .05))) for p, q, s in zip(tx[:, 2], rx[:, 2], across)]
    e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / C0); sel = (e >= .5) & (e <= 12.)
    op = B[:, sel] @ np.linalg.solve(B.conj().T @ B + 2. * np.eye(len(e)), B.conj().T)[sel]; R = (G / np.where(A == 0, 1, A)[:, None]) @ op.T; T = np.zeros_like(G)
    for k in sorted(set(keys)):
        all_ = np.array([q == k for q in keys]); m = good & all_
        if m.sum() < 10: continue
        Vt = np.linalg.svd(R[m], full_matrices=False)[2][:3]; T[all_] = R[all_] @ Vt.conj().T @ Vt
    z["H_hollow"] = (X - A[:, None] * T * np.exp(-2j * np.pi * f * L[:, None] / C0)).astype(np.complex64)
    d = np.arange(.25, 6.001, .05); lv = 20 * np.log10(np.median(np.abs((T[good] * w) @ np.exp(2j * np.pi * np.outer(f, 2 * d) / C0)) / w.sum(), 0) + 1e-12)
    grey = []
    for x, on in zip(d, (d <= 1.5) | (lv >= -40.)):
        if on and grey and x - grey[-1][1] < .06: grey[-1][1] = round(float(x), 2)
        elif on: grey.append([round(float(x), 2), round(float(x), 2)])
    return z, grey

def numbers(q, M):
    """[true m, false m, drawn m, true under 6 m, false under 6 m, all wall m], and true m with walls moved 1.0 and 2.5 m"""
    both = ("ground", "up"); a = V.score(q, M, both); near = [(k, p) for k, p in M if V.from_face(q, p) < 6]
    W = dict(q, W=[w for w in q["W"]]); P = V.R.places(W); got = {}
    for k, p in near: got.setdefault(k, []).append(p)
    un = lambda z: V.unseen_depth(q, V.from_face(q, z))
    h6 = sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(P) for z in m if not un(z) and V.from_face(q, z) < 6)
    w6 = sum(not any(abs(z - p) <= .3 for z in P[k] if not un(z)) for k, p in near)
    return np.array([a[0] * .1, a[2] * .1, a[3] * .1, h6 * .1, w6 * .1, a[1] * .1]), [V.score(q, M, both, s)[0] * .1 for s in (1., 2.5)]

def main(files):
    tmp = tempfile.mkdtemp(prefix="r3_", dir="/tmp/claude-1000/s/314614984985/scratchpad/raven"); atexit.register(shutil.rmtree, tmp, True)
    for f in files:
        name = os.path.basename(f); z, grey = remove(f); out = {"scan": name, "grey_m_behind_face": grey}
        copy = f"{tmp}/{name}"; np.savez(copy, **z)
        for tag, path in (("before", f), ("rank3", copy)):
            q, _ = V.face(path)
            for lim in LIMITS:
                M = [(k, p) for k, p in V.R.lines(q, "C", lim) if not V.unseen_depth(q, V.from_face(q, p))] if q["heard"] else []
                n, moved = numbers(q, M)
                print(f"{name[11:-4]} {tag:6s} {lim:.0f}: true {n[0]:.1f} of {n[5]:.1f} m, false {n[1]:.1f}, drawn {n[2]:.1f} | under 6 m true {n[3]:.1f}, false {n[4]:.1f} | walls moved 1.0/2.5 m true {moved[0]:.1f}/{moved[1]:.1f}{'' if q['heard'] else ' | FACE NOT HEARD'}", flush=True)
                out[f"{tag}{lim:.0f}"] = [dict(v=round(float(V.from_face(q, p)), 2), u=round(float(q["u"][k]), 2)) for k, p in M]
        os.remove(copy)
        print(f"   grey strips (a wall along the whole side could hide there), m behind the face: " + ", ".join(f"{a} to {b}" for a, b in grey), flush=True)
        json.dump(out, open(f"{OUT}/rank3_{name[11:-4]}.json", "w"))

if __name__ == "__main__": main(sys.argv[1:])
