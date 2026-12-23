"""Check of the hollow-block solver (block_shape.layers, the one sim/hollow.py calls with N=6) against a separate
method: finite differences of the Helmholtz equation on a 2 mm grid, one period wide, open ends solved exactly on
the grid. Field along the webs. CALCULATED, 2D, no measurement. Block shapes span the ranges in sim/hollow.py."""
import numpy as np, scipy.sparse as sp, sys, time
from scipy.sparse.linalg import splu
import block_shape as B
C0 = 299792458.0

def fdfd(L, f, period, angle, h=.002):
    ny = int(round(period / h)); hy = period / ny; k0 = 2 * np.pi * f / C0; kb = k0 * np.sin(np.radians(angle))
    edges = np.r_[0, np.cumsum([t for t, _ in L])]; pad = 3 * h; nx = int(np.ceil((edges[-1] + 2 * pad) / h))
    over = lambda a, b, lo, hi: np.clip(np.minimum(b, hi) - np.maximum(a, lo), 0, None)
    xa = np.arange(nx) * h - pad - h / 2; ya = np.arange(ny) * hy; E = np.ones((nx, ny), complex)          # cell means of eps
    for i, (t, cells) in enumerate(L):
        wx = over(xa, xa + h, edges[i], edges[i + 1]) / h; a = 0.; prof = np.zeros(ny, complex)
        for w, e in cells: prof += e(f) * over(ya, ya + hy, a * period, (a + w) * period) / hy; a += w
        E += wx[:, None] * (prof - 1)[None, :]
    D = sp.lil_matrix((ny, ny), dtype=complex); ph = np.exp(1j * kb * period)
    for j in range(ny):
        D[j, j] = -2; D[j, (j + 1) % ny] += ph if j == ny - 1 else 1; D[j, (j - 1) % ny] += 1 / ph if j == 0 else 1
    D = D.tocsr() / hy ** 2
    # modes of the grid across one period, and how each travels along x in air
    ky = kb + 2 * np.pi * np.fft.fftfreq(ny, hy); Q = np.exp(1j * np.outer(ya, ky)) / np.sqrt(ny); lam = (2 * np.cos(ky * hy) - 2) / hy ** 2
    s = 2 - h * h * (k0 ** 2 + lam); z = (s + np.sqrt(s.astype(complex) ** 2 - 4)) / 2
    z = np.where(np.abs(z) > 1 + 1e-12, 1 / z, z); z = np.where((np.abs(np.abs(z) - 1) <= 1e-12) & (z.imag < 0), z.conj(), z)
    G = (Q * z) @ Q.conj().T                                                                               # out-going: next cell = G cell
    Tx = sp.diags([1, 1], [-1, 1], (nx, nx)); A = (sp.kron(Tx, sp.eye(ny)) / h ** 2 + sp.kron(sp.eye(nx), D - 2 / h ** 2 * sp.eye(ny)) + sp.diags(k0 ** 2 * E.ravel())).tolil()
    A[:ny, :ny] = A[:ny, :ny].toarray() + G / h ** 2; A[-ny:, -ny:] = A[-ny:, -ny:].toarray() + G / h ** 2
    q0 = Q[:, 0]; z0 = z[0]; inc0 = q0 * np.sqrt(ny)                                                        # incident wave = z0'^n on the grid
    rhs = np.zeros(nx * ny, complex); zi = 1 / z0                                                           # incident wave: z0 per cell to the right
    rhs[:ny] = -(inc0 * zi - G @ inc0) / h ** 2
    u = splu(A.tocsc()).solve(rhs).reshape(nx, ny)
    m0 = lambda v: (q0.conj() @ v) / np.sqrt(ny)
    r = m0(u[0]) - 1; t = m0(u[-1])
    xin = edges[0] - (xa[0] + h / 2); xout = (xa[-1] + h / 2) - edges[-1]; kx = -1j * np.log(zi)             # refer to the two faces, straight beam only
    return r * np.exp(2j * kx * xin), t * np.exp(-1j * kx * (xin + xout))

def shapes():
    out = []
    for name, t, shell, per, share, pl in (("20 cm, webs 20 cm, 62 %", .2, .035, .2, .62, .015), ("20 cm, webs 13 cm, 60 %", .2, .028, .13, .60, .010),
                                           ("20 cm, webs 20 cm, 65 %", .2, .042, .2, .65, .020), ("10 cm, webs 20 cm, 62 %", .1, .024, .2, .62, .015), ("10 cm, webs 13 cm, 62 %", .1, .020, .13, .62, .015)):
        a = 2 * shell / t; web = (share - a) / (1 - a) * per
        out.append((name, per, B.hollow(shell, web, per, pl, B.eps(5.8, .057), B.eps(4.2, .03), t)))
    return out

if __name__ == "__main__":
    t0 = time.time()
    # first, an even slab, where the answer is known exactly
    e = B.eps(5.8, .057); slab = [(.2, [(1., e)])]
    for f in (1.6e9, 4.8e9):
        r, t = fdfd(slab, f, .2, 0); R, T = B.layers([(.2, [(1., e(f))])], f, .2, 0, N=6)
        print(f"even slab {f/1e9} GHz: |t| differs {20*np.log10(abs(t)/abs(T)):+.2f} dB, |r| {20*np.log10(abs(r)/abs(R)):+.2f} dB")
    F = np.arange(1.6e9, 4.81e9, .1e9); allT, allR, allN, all16 = [], [], [], []; tone16 = []
    for name, per, L in shapes():
        for ang in (0, 40):
            v = np.array([fdfd(L, f, per, ang) for f in F])
            six = np.array([B.layers([(d, [(w, ef(f)) for w, ef in c]) for d, c in L], f, per, ang, N=6) for f in F])
            fine = np.array([B.layers([(d, [(w, ef(f)) for w, ef in c]) for d, c in L], f, per, ang, N=16) for f in F])
            band = lambda x, q: np.array([10 * np.log10(np.mean(np.abs(x[(F >= lo - 1e6) & (F <= lo + .8e9 + 1e6), q]) ** 2)) for lo in (1.6e9, 2.4e9, 3.2e9, 4.0e9)])
            dT = band(six, 1) - band(v, 1); dR = band(six, 0) - band(v, 0); tone = 20 * np.log10(np.abs(six[:, 1]) / np.abs(v[:, 1])); toneR = 20 * np.log10(np.abs(six[:, 0]) / np.abs(v[:, 0]))
            loud = 20 * np.log10(np.abs(v[:, 0])) > -15
            all16 += list(band(fine, 1) - band(v, 1)); tone16 += list(np.abs(20 * np.log10(np.abs(fine[:, 1]) / np.abs(v[:, 1])))); allT += list(dT); allR += list(dR); allN += list(band(six, 1) - band(fine, 1))
            print(f"{name}, {ang} deg: passage by band {np.round(dT,2)} dB, reflection {np.round(dR,2)} dB; worst tone passage {np.abs(tone).max():.2f} dB, reflection where louder than -15 dB {np.abs(toneR[loud]).max():.2f} dB", flush=True)
    print(f"largest band difference: passage {np.abs(allT).max():.2f} dB, reflection {np.abs(allR).max():.2f} dB; 6 against 16 waves, passage {np.abs(allN).max():.2f} dB; {time.time()-t0:.0f} s")
    tone16 = np.array(tone16); print(f"16 waves against the grid: passage by band up to {np.abs(all16).max():.2f} dB; single tones: median {np.median(tone16):.2f} dB, {100*np.mean(tone16>3):.1f} % of tones over 3 dB, worst {tone16.max():.2f} dB")
