"""Seal's sums for P8.7 to P9.5 (calculated, not measured): radio rule average power, person heat, inner-wall stripe on the outer face,
CO2 rise, sound through a block wall, water film on the outer wall, antenna sway, and two speed checks on a stored scan (G502 west)."""
import numpy as np, os
c = 299792458.; e0 = 8.854e-12
print("1 mean density of 1 uW over 3.2 GHz:", round(-30 - 10*np.log10(3200), 1), "dBm/MHz; over 3.1-4.8 LDC -41.3 gives total dBm", round(-41.3+10*np.log10(1700), 1))
# 2 heat: block 20 cm
L, a = .20, 5e-7
print("2 heat time through 20 cm block L^2/(pi^2 a):", round(L*L/np.pi**2/a/3600, 1), "h (one time constant)")
print("  person 100 W spread over 40 m2 of wall, extra flux W/m2:", 100/40, "-> outer face rise at h=15 W/m2K, steady after a day, K:", round(100/40/15*0.3, 3), "(0.3 = share through outer wall, assumed)")
# 3 2D conduction: outer wall 20 cm (k=1.0), inner wall 20 cm joins it; what differs on the outer face
def stripe(dT, foam=0.0, k_in=1.0):
    h = .01; W = 1.2; nx = int(W/h); n_f = int(round(foam/h)); n_w = 20; n_s = 40; ny = n_f + n_w + n_s
    k = np.zeros((ny, nx)); k[:n_f] = .035; k[n_f:n_f+n_w] = 1.0; j0 = nx//2 - 10; k[n_f+n_w:, j0:j0+20] = k_in
    solid = k > 0; idx = -np.ones(k.shape, int); idx[solid] = np.arange(solid.sum())
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    R, C, V = [], [], []; b = np.zeros(solid.sum()); ho, hi = 15., 8.
    for y in range(ny):
        for x in range(nx):
            if not solid[y, x]: continue
            i = idx[y, x]; d = 0.
            for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                if 0 <= yy < ny and 0 <= xx < nx and solid[yy, xx]:
                    g = 2/(1/k[y, x] + 1/k[yy, xx]); R.append(i); C.append(idx[yy, xx]); V.append(-g); d += g
                elif yy < 0:
                    g = 1/(1/(ho*h) + 1/(2*k[y, x])); d += g; b[i] += g*dT
                elif 0 <= xx < nx:                      # indoor face (air at 0)
                    g = 1/(1/(hi*h) + 1/(2*k[y, x])); d += g
                elif yy >= ny: pass
            R.append(i); C.append(i); V.append(d)
    T = sl.spsolve(sp.csr_matrix((V, (R, C))), b)
    q = (dT - T[idx[0]]) / (1/ho + h/(2*k[0]))
    Ts = dT - q/ho
    return abs(Ts[nx//2] - Ts[3]), abs(Ts[nx//2]-Ts[3])
for dT, foam in ((5, 0), (10, 0), (20, 0), (10, .05)):
    print(f"3 stripe on outer face, outdoor-indoor {dT} K, foam {foam*100:.0f} cm: {stripe(dT, foam)[0]:.3f} K (steady state, camera noise about 0.05 K)")
# 4 CO2
V = 1000.
for ach in (.25, .5, 1., 2.5):
    for n in (1, 4): print(f"4 CO2 rise, {n} persons, {V:.0f} m3, {ach} air changes/h: {n*0.005e-3*3600/(ach*V)*1e6:.0f} ppm; rise in one 40 m3 shut room at {ach}: {n*0.005e-3*3600/(ach*40)*1e6:.0f} ppm")
# 5 sound outside a wall of 45 dB
for name, inside in (("talking at 1 m", 60), ("breathing at 1 m", 15), ("shouting", 85)):
    print(f"5 {name}: {inside} dB inside -> about {inside-45} dB outside (street night 40 to 50 dB)")
# 6 water film on a 20 cm solid block wall, straight on
def slab(layers, f):
    M = np.eye(2)[None].repeat(len(f), 0).astype(complex)
    for eps, sig, d in layers:
        n = np.sqrt(eps - 1j*sig/(2*np.pi*f*e0)); ph = 2*np.pi*f/c*n*d
        m = np.array([[np.cos(ph), 1j*np.sin(ph)/n], [1j*n*np.sin(ph), np.cos(ph)]]).transpose(2, 0, 1); M = M @ m
    A, B, C, D = M[:, 0, 0], M[:, 0, 1], M[:, 1, 0], M[:, 1, 1]; den = A+B+C+D
    return (A+B-C-D)/den, 2/den
for lo, hi in ((1.6e9, 4.8e9), (2.4e9, 2.4835e9)):
    f = np.linspace(lo, hi, 201); wall = (5.3, .05, .2)
    r0, t0 = slab([wall], f)
    for d in (1e-4, 5e-4, 2e-3):
        r, t = slab([(78 - 10j, 0, d), wall], f)
        print(f"6 band {lo/1e9:.1f}-{hi/1e9:.1f} water {d*1e3} mm: wall echo {10*np.log10(np.mean(abs(r)**2)/np.mean(abs(r0)**2)):+.1f} dB, one way through {10*np.log10(np.mean(abs(t)**2)/np.mean(abs(t0)**2)):+.1f} dB, echo left after subtracting dry {20*np.log10(np.linalg.norm(r-r0)/np.linalg.norm(r0)):+.0f} dB")
# 7 antenna sway
for f in (2.4e9, 3.2e9):
    for d in (1e-5, 1e-4, 1e-3): print(f"7 sway {d*1e3} mm at {f/1e9} GHz: leftover of wall echo {20*np.log10(2*np.sin(2*np.pi*f*d/c)):.0f} dB")
# 8 stored scan: rank across places, and interpolation between places
z = np.load("/home/hex/Clew/results/oneside/around/profile/G502_west.npz", allow_pickle=True)
S, x = z["S"], z["x"]; print("8 places", len(x), "step m", round(float(np.median(np.diff(x))), 3))
for b in range(S.shape[3]):
    M = S[0, :, :, b]; s = np.linalg.svd(M, compute_uv=False); e = np.cumsum(s**2)/np.sum(s**2)
    half = M.copy(); half[1:-1:2] = (M[0:-2:2] + M[2::2])/2
    err = np.linalg.norm(half[1:-1:2]-M[1:-1:2])/np.linalg.norm(M[1:-1:2])
    print(f"  band {b}: rank for 99% / 99.99% energy {np.searchsorted(e,.99)+1} / {np.searchsorted(e,.9999)+1} of {min(M.shape)}; every second place guessed by the mean of its neighbours: error {20*np.log10(err):.0f} dB")
# 9 more cases for 3: stronger inner wall (concrete k 2.3), and two rooms at different air temperature (step on the outer face)
def outer(dT_l, dT_r, k_in=1.0, wt=20):
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    h = .01; nx = 160; ny = 60; k = np.zeros((ny, nx)); k[:20] = 1.0; j0 = nx//2 - wt//2; k[20:, j0:j0+wt] = k_in
    solid = k > 0; idx = -np.ones(k.shape, int); idx[solid] = np.arange(solid.sum()); R, C, V = [], [], []; b = np.zeros(solid.sum())
    for y in range(ny):
        for x in range(nx):
            if not solid[y, x]: continue
            i = idx[y, x]; d = 0.
            for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                if 0 <= yy < ny and 0 <= xx < nx and solid[yy, xx]:
                    g = 2/(1/k[y, x] + 1/k[yy, xx]); R.append(i); C.append(idx[yy, xx]); V.append(-g); d += g
                elif yy < 0: g = 1/(1/(15*h) + 1/(2*k[y, x])); d += g          # outdoor air at 0
                elif 0 <= xx < nx: g = 1/(1/(8*h) + 1/(2*k[y, x])); d += g; b[i] += g*(dT_l if x < nx//2 else dT_r)
            R.append(i); C.append(i); V.append(d)
    T = sl.spsolve(sp.csr_matrix((V, (R, C))), b); q = T[idx[0]]/(1/15 + h/2/k[0]); return q/15
for k_in, wt in ((2.3, 20), (2.3, 40), (1.0, 10)):
    s = outer(-10, -10, k_in, wt); print(f"9 inner piece k={k_in}, {wt} cm, indoor 10 K colder: outer face stripe {abs(s[80]-s[5]):.3f} K")
s = outer(-10, -2); print(f"9 two rooms 8 K apart: outer face step between the rooms {abs(s[-5]-s[5]):.2f} K")

# ---- part 10: numbers behind rows that were ruled out from memory (calculated)
import math as m
print("10a gravity of 70 kg at 3 m: %.1e m/s2; gravimeter reading step 0.1 microGal = 1e-9, repeatability 5 microGal = 5e-8" % (6.674e-11 * 70 / 9))
# 10b muons beside a person at 3 m, 1 m2 detector, 120 s; vertical intensity 70 /m2/s/sr (PDG), taken as the best case
rate = 70 * 0.7 / 9; n = rate * 120; print("10b best case %.1f muons/s through the person, %.0f in 120 s, noise %.0f; a 2 %% change (assumed) is %.0f muons; hours for 5 sigma %.1f; at 80 deg from vertical (cos^2) %.0f counts" % (rate, n, n ** .5, .02 * n, (5 / .02) ** 2 / rate / 3600, n * m.cos(m.radians(80)) ** 2))
# 10c concrete at high frequency, ITU-R P.2040 values as coded in Sionna, loss through 6.8 cm (two block shells)
for f, e, c, d in ((100, 5.24, .0462, .7822), (300, 5.17, .0145, 1.09)):
    a = 1636 * c * f ** d / e ** .5; print("10c %d GHz: %.0f dB/m, %.0f dB through 6.8 cm one way" % (f, a, a * .068))
print("10d distance cell of a 25 kHz radio channel: %.1f km; of GPS C/A code (1.023 MHz): %.0f m" % (3e8 / (2 * 25e3) / 1e3, 3e8 / (2 * 1.023e6)))
# 10e Wi-Fi flags over 120 s = 24 slots of 5 s, false 2.9 % and detection 86.8 % per slot, slots taken as independent
tail = lambda p, k: sum(m.comb(24, i) * p ** i * (1 - p) ** (24 - i) for i in range(k, 25))
for k in (1, 2, 3, 4): print("10e flag needs %d of 24 slots: empty room flagged %.3f; room with movement in 4 slots flagged %.3f" % (k, tail(.029, k), sum(m.comb(4, i) * .868 ** i * .132 ** (4 - i) * sum(m.comb(20, j) * .029 ** j * .971 ** (20 - j) for j in range(max(0, k - i), 21)) for i in range(5))))

# ---- part 11: first bench test at 1 microwatt (-30 dBm) instead of 1 mW; levels from docs/research/one-side/G_buy_list.md (modelled)
echo = -77 - 30; J1 = 4 * m.pi * .0025 / .125 / 2; line = 20 * m.log10(J1); sweeps = 120 / .5
for name, floor in (("typical", -85), ("worst", -65)):
    snr = echo - floor + 10 * m.log10(401) + 10 * m.log10(sweeps) + line
    print("11 %s analyser, 1 kHz IF: person echo %d dBm, per point %d dB, breathing line %.1f dB, 120 s of %d sweeps: %.0f dB over noise" % (name, echo, echo - floor, line, sweeps, snr))

# ---- part 12: what an outer face shows at night in the UAE: outdoor 30 C, indoor 23 C (assumed), steady state, no sun history, 2D (calculated)
def face(k_wall, col=0.0, cover=0.0, dT=7.0):
    """outer-face temperature minus its value far from the feature. col: width of a concrete column through the wall (m); cover: added R of furniture, 1.2 m wide, on the inner face."""
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    h = .02; nx = 200; ny = 10; k = np.full((ny, nx), k_wall)
    if col: n = int(round(col / h)); k[:, nx//2 - n//2: nx//2 - n//2 + n] = 2.3
    Rin = np.full(nx, 1/8.); 
    if cover: Rin[nx//2 - 30: nx//2 + 30] += cover
    idx = np.arange(ny*nx).reshape(ny, nx); R, C, V = [], [], []; b = np.zeros(ny*nx)
    for y in range(ny):
        for x in range(nx):
            i = idx[y, x]; d = 0.
            for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                if 0 <= yy < ny and 0 <= xx < nx: g = 2/(1/k[y, x] + 1/k[yy, xx]); R.append(i); C.append(idx[yy, xx]); V.append(-g); d += g
                elif yy < 0: d += 1/(1/(15*h) + 1/(2*k[y, x]))
                elif yy >= ny: g = 1/(Rin[x]/h + 1/(2*k[y, x])); d += g; b[i] -= g*dT          # indoor is colder than outdoor
            R.append(i); C.append(i); V.append(d)
    T = sl.spsolve(sp.csr_matrix((V, (R, C))), b); q = T[idx[0]] / (1/15 + h/2/k[0]) / 15
    return q - q[5]
for name, kw in (("plain block U 2.5", 1.0), ("insulated block U 0.57", .126)):
    a = face(kw, cover=1.0); b = face(kw, col=.20)
    print("12 %s: wardrobe (added R 1.0, 1.2 m wide) %.2f K at its middle; 20 cm concrete column %.2f K" % (name, a[100], b[100]))
