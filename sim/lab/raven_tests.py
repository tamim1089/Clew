"""Raven: quick decisions on stored G502 scans, 1 m, east and west, simulated. Same scorer as claude_p1_score4.py (drawing limit picked with the true plan).
Modes: model:<mm>  subtract an exact outside model whose positions are wrong by <mm> rms (per standing place)
       mag:0       subtract the outside by strength only (power maps), exact model
       jit:<mm>    yard gone, random position error;  drift:<mm>  yard gone, error that wanders <mm> per metre
       every:<k>   yard gone, keep every k-th standing place;  len:<m>  yard gone, keep the first <m> metres of walk
       noise:<x>   x = 0 no receiver noise, 1 normal, 3 three times (yard gone);  full:<x> same with the yard there
       srme:<m>    fit the yard from the outer wall's own echo, place by place over +-<m> of walk, and take it off"""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, neon_hood_reconstruct as H
C = 299792458.; D = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"; T = tempfile.mkdtemp(); GN = {"east": (2.08, 4.15), "west": (2.49, 5.65)}
def focus(s, a, h, keep=None, noise=True):
    d = {k: a[k] for k in a.files}; d["H_hollow"] = h
    if keep is not None: d.update(H_hollow=h[keep], tx=a["tx"][keep], rx=a["rx"][keep])
    p = f"{T}/raw_hollow_G502_{s}_t.npz"; np.savez(p, **d); r = H.focus_side_fullband(p, "G502", s, add_thermal_noise=noise); os.remove(p); return r[1], r[2], r[3]
def srme(s, a, b, win):
    h = a["H_hollow"].astype(complex); f = a["freqs"]; g, n = GN[s]; A = 1.0; N = 4096; df = f[1] - f[0]; r = np.arange(N) * C / (N * df) / 2
    x = np.abs(r - A - .05); gate = np.where(x < .25, 1., np.where(x < .4, .5 + .5 * np.cos(np.pi * (x - .25) / .15), 0.))
    W = np.fft.fft(np.fft.ifft(h, N, axis=1) * gate, axis=1)[:, :len(f)]; y = h - W
    deps = [g, 2 * g - A, 2 * g, n, n - A, g + n, 2 * n - A, g - A, n - 2 * A, n + g - A]
    taps = sorted({round(float(d + q), 3) for d in deps if d > .5 for q in (-.05, 0, .05)}); E = np.exp(-2j * np.pi * np.outer(taps, f) * 2 / C)
    u = np.round(a["tx"][:, 0], 2); out = h.copy()
    for p in np.unique(u):
        m = np.abs(u - p) <= win; here = u == p; ww = (np.abs(W[m]) ** 2).sum(0); M = (E.conj() * ww[None]) @ E.T; v = E.conj() @ (W[m].conj() * y[m]).sum(0)
        c = np.linalg.solve(M + 1e-3 * np.real(np.trace(M)) / len(taps) * np.eye(len(taps)), v); out[here] -= W[here] * (c @ E)[None]
    truth = h - b["H_hollow"]; hw = np.hanning(len(f)); q = lambda z: (np.abs(np.fft.ifft(z * hw, N, axis=1))[:, (r > A + 1.3) & (r < A + 9)] ** 2).mean()
    print(f"  {s}: yard part 1.3 to 9 m behind the wall changed by {10*np.log10(q(out - b['H_hollow'])/q(truth)):.1f} dB (minus = removed)", flush=True)
    return out
def get(s, kind):
    k, v = kind.split(":"); v = float(v); a, b = np.load(D % (s, "none")), np.load(D % (s, "noext")); A, B = a["H_hollow"].astype(complex), b["H_hollow"].astype(complex); f = a["freqs"]; u = a["tx"][:, 0]
    _, ip = np.unique(np.round(a["tx"], 3), axis=0, return_inverse=True); ip = ip.ravel(); g = np.random.default_rng(3 if s == "west" else 4)
    late = lambda e: np.exp(-4j * np.pi * f[None] * e[:, None] / C)
    if k == "model": return focus(s, a, A - (A - B) * late(g.normal(0, v * 1e-3, ip.max() + 1)[ip]))
    if k == "mag":
        x, d, M = focus(s, a, A); _, _, Y = focus(s, a, A - B, noise=False)
        return x, d, 10 * np.log10(np.maximum(10 ** (M / 10) - 10 ** (Y / 10), 10 ** (M / 10) * 1e-3))
    if k == "jit": return focus(s, a, B * late(g.normal(0, v * 1e-3, ip.max() + 1)[ip]))
    if k == "drift":
        us = np.unique(np.round(u, 2)); w = np.r_[0, np.cumsum(g.normal(0, 1, len(us) - 1) * np.sqrt(np.diff(us)))] * v * 1e-3
        return focus(s, a, B * late(np.interp(u, us, w)))
    if k in ("every", "len"):
        us = np.unique(np.round(u, 2)); sel = us[::int(v)] if k == "every" else us[us <= us[0] + v]; m = np.isin(np.round(u, 2), sel); print(f"  {s}: {len(sel)} of {len(us)} places"); return focus(s, a, B, keep=m)
    if k in ("noise", "full"):
        base = B if k == "noise" else A
        if v == 0: return focus(s, a, base, noise=False)
        if v == 1: return focus(s, a, base)
        rng = np.random.default_rng(7); sig = np.std(focus_noise(a)) * v
        return focus(s, a, base + (rng.standard_normal(base.shape) + 1j * rng.standard_normal(base.shape)) * sig / np.sqrt(2), noise=False)
    if k == "srme": return focus(s, a, srme(s, a, b, v))
def focus_noise(a):  # the 1 uW thermal noise level used by neon_hood_reconstruct
    tx = a["tx"]; span = np.ptp(tx[:, 0]) + 0.4; t = (128 / 8 / 1.2) / (len(tx) / span) / len(a["freqs"]); sig = np.sqrt(1.380649e-23 * 290 * 10 ** .6 / (t * 1e-6 * 10 ** .6))
    return np.random.default_rng(1).standard_normal(1000) * sig
if __name__ == "__main__":
    for k in sys.argv[1:]: S4.score(get, k)
