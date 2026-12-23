"""Round 3 batch on the aimed G502 scans (simulated, one house): surface multiple prediction (P2.7.15), strengths-only filter (P2.8.20), all together (P2.9.20). Usage: <side>
Kill lines: P2.7.15 dies if the predicted copy takes off under 6 dB. P2.8.20: "strengths lost the value" dies if the strength-only filter is within 6 dB of the complex one."""
import sys; side = sys.argv[1]; sys.argv = ["x", "-", side]
exec(open("sim/lab/raven_p1.py").read().split('if mode == "mean":')[0].replace("mode, side = sys.argv[1], sys.argv[2]", "mode = '-'"))
with quiet(): import raven_remove as M_
z, X, G, A, L, f, keys = M_.read(src); e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / M_.C0); sel = (e >= .5) & (e <= 12.)
op = B.conj().T @ B + 2. * np.eye(len(e)); op = np.linalg.solve(op, B.conj().T); R = (G / A[:, None]) @ op.T; groups = [np.array([q == k for q in keys]) for k in sorted(set(keys))]
def out(T, label, name):
    y = dict(z); y["H_hollow"] = (X - A[:, None] * (T[:, sel] @ B[:, sel].T) * np.exp(-2j * np.pi * f * L[:, None] / M_.C0)).astype(np.complex64); p = save(y, name); print(f"{side} {label}: {level(p)}", flush=True); return p
def srme(Rr):
    P = np.conj(Rr[:, ::-1]); e_rev = -e[::-1]; P = np.array([np.interp(e, e_rev, r.real) + 1j * np.interp(e, e_rev, r.imag) for r in P]); T = np.zeros_like(Rr)
    for m in groups:
        a = np.vdot(P[m][:, sel], Rr[m][:, sel]) / np.vdot(P[m][:, sel], P[m][:, sel]); T[m] = a * P[m]
    return T
def rank3(Y):
    T = np.zeros_like(Y)
    for m in groups:
        if m.sum() < 10: continue
        Vt = np.linalg.svd(Y[m][:, sel], full_matrices=False)[2][:3]; T[np.ix_(m, sel)] = Y[m][:, sel] @ Vt.conj().T @ Vt
    return T
print(f"{side} untouched: {level(src)}; {score(src)[2]}")
p = out(srme(R), "P2.7.15 copy predicted from the direct garden echo, fitted and taken off", "a"); print(f"{side} P2.7.15 {score(p)[2]}")
T3 = rank3(R); out(T3, "P2.8.20 3 patterns, complex", "b")
S3 = rank3(np.abs(R).astype(complex)); out(np.minimum(np.abs(S3), np.abs(R)) * np.exp(1j * np.angle(R)), "P2.8.20 3 patterns, strengths only", "c")
p = out(T3 + srme(R - T3), "P2.9.20 3 patterns then predicted copy", "d"); print(f"{side} P2.9.20 {score(p)[2]}")
