"""Two full-wave checks in 2D, field along the wall / along the body. CALCULATED, no measurement, no ray tracing.
1. Line source in front of a concrete slab: exact reflected field (plane-wave integral) against what one mirror ray gives.
   The difference holds creeping, lateral and leaking waves.
2. A metal cylinder (stand-in for a body, radius 15 cm) 5 cm in front of a metal cabinet (1.0 x 0.5 m), method of moments."""
import numpy as np
from scipy.special import hankel1
C0, E0 = 299792458.0, 8.8541878128e-12
F = np.arange(1.6e9, 4.81e9, .05e9)

def slabR(kx, k0, f, d, eps=5.24, sig=None):
    sig = 0.0462 * (f / 1e9) ** 0.7822 if sig is None else sig          # ITU-R P.2040 concrete
    e = eps + 1j * sig / (2 * np.pi * f * E0); kz = np.sqrt(k0 ** 2 - kx ** 2 + 0j); q = np.sqrt(e * k0 ** 2 - kx ** 2 + 0j)
    r = (kz - q) / (kz + q); p = np.exp(2j * q * d); return r * (1 - p) / (1 - r * r * p)

def slab_field(f, d, X, Z, R=slabR, n=6000):
    """source and receiver Z m (total of both) from the face, X m apart. G = (i/4) H0 in free space"""
    k0 = 2 * np.pi * f / C0
    t = (np.arange(n) + .5) / n * np.pi - np.pi / 2; kx = k0 * np.sin(t)
    a = 1j / (4 * np.pi) * np.sum(R(kx, k0, f, d) * np.exp(1j * (kx * X + k0 * np.cos(t) * Z))) * np.pi / n
    um = np.arcsinh(30 / (k0 * Z)); u = (np.arange(n) + .5) / n * um; kx = k0 * np.cosh(u); kz = 1j * k0 * np.sinh(u)      # waves that die away from the face
    v = R(kx, k0, f, d) * np.exp(1j * kz * Z) * 2 * np.cos(kx * X)
    return a + 1j / (4 * np.pi) * np.sum(v) * (um / n) / 1j

def slab_check():
    k0 = 2 * np.pi * 3.2e9 / C0; one = lambda kx, k0_, f, d: np.ones_like(kx) + 0j
    got = slab_field(3.2e9, .2, 1.0, 2.0, R=one); want = .25j * hankel1(0, k0 * np.hypot(1, 2))
    print(f"check, perfect mirror: integral against exact image, {abs(got-want)/abs(want):.1e} relative error")
    for d in (.20, .25):
        for dist in (1.0, 3.0):
            for X in (0.0, 1.0, 2.0, 4.0):
                miss, face = [], []
                for f in F:
                    k0 = 2 * np.pi * f / C0; Z = 2 * dist; L = np.hypot(X, Z); ray = slabR(np.array([k0 * X / L]), k0, f, d)[0] * .25j * hankel1(0, k0 * L)
                    ex = slab_field(f, d, X, Z); miss.append(ex - ray); face.append(ray)
                miss, face = np.array(miss), np.array(face)
                # as the map sees it: tones into delay, strongest part of each
                w = np.hanning(len(F)); tau = np.arange(0, 40e-9, .05e-9) + np.hypot(X, 2 * dist) / C0 - 3e-9; T = np.exp(-2j * np.pi * np.outer(tau, F))
                pm, pf = np.abs(T @ (w * miss)).max(), np.abs(T @ (w * face)).max()
                print(f"slab {d*100:.0f} cm, {dist:.0f} m off, antennas {X:.0f} m apart: part the ray lacks is {20*np.log10(pm/pf):6.1f} dB against the wall echo (all tones {10*np.log10(np.mean(abs(miss)**2)/np.mean(abs(face)**2)):6.1f} dB)", flush=True)

def segments(poly, step):
    p, w = [], []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / step))); s = (np.arange(n) + .5) / n
        p.append(a + s[:, None] * (b - a)); w.append(np.full(n, np.linalg.norm(b - a) / n))
    return np.vstack(p), np.concatenate(w)

def mom(parts, f, src):
    """parts: list of (outline, inner points). Field thrown back to the sender's place (the sender itself)"""
    k = 2 * np.pi * f / C0; lam = C0 / f
    P, W, I = [], [], []
    for poly, inner in parts:
        p, w = segments(poly, lam / 10); P.append(p); W.append(w); I.append(inner)
    P, W, I = np.vstack(P), np.concatenate(W), np.vstack(I)
    R = np.linalg.norm(P[:, None] - P[None], axis=2); np.fill_diagonal(R, 1)
    Z = .25j * hankel1(0, k * R) * W[None, :]
    np.fill_diagonal(Z, .25j * W * (1 + 2j / np.pi * (np.log(k * W * 1.781072 / 4) - 1)))
    Zi = .25j * hankel1(0, k * np.linalg.norm(I[:, None] - P[None], axis=2)) * W[None, :]                        # inside points stop false ringing
    A = np.vstack([Z, Zi]); inc = lambda q: .25j * hankel1(0, k * np.linalg.norm(q - src, axis=1))
    J = np.linalg.lstsq(A, np.r_[inc(P), inc(I)], rcond=None)[0]
    return -np.sum(.25j * hankel1(0, k * np.linalg.norm(P - src, axis=1)) * W * J)

def body_check():
    import sys
    a = .15; t = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    cab = np.array([[-.5, 0], [.5, 0], [.5, .5], [-.5, .5]])                      # front face at y = 0, cabinet behind it
    cin = np.array([[x, y] for x in (-.37, -.13, .11, .34) for y in (.13, .31)])
    body = lambda x: (np.c_[x + a * np.cos(t), -(a + .05) + a * np.sin(t)], np.array([[x, -(a + .05)], [x + .06, -(a + .09)], [x - .05, -(a + .02)]]))
    for dist, ang in ([(20, 0), (20, 30)] if "far" in sys.argv else [(1, 0), (1, 30), (3, 0), (3, 30), (3, 55)]):
        c = np.array([0, -(a + .05)]); src = c + dist * np.array([np.sin(np.radians(ang)), -np.cos(np.radians(ang))])
        both = np.array([mom([body(0), (cab, cin)], f, src) for f in F]); b = np.array([mom([body(0)], f, src) for f in F]); w_ = np.array([mom([(cab, cin)], f, src) for f in F])
        h = np.hanning(len(F)); tau = np.arange(-4e-9, 14e-9, .05e-9) + 2 * dist / C0; T = np.exp(-2j * np.pi * np.outer(tau, F))
        pk = lambda v: np.abs(T @ (h * v)).max(); pw = lambda v: 10 * np.log10(np.mean(abs(v) ** 2))
        print(f"body 5 cm before a metal cabinet, {dist} m, {ang} deg: both together against sum of the two alone {pw(both)-pw(b+w_):+5.1f} dB (all tones), {20*np.log10(pk(both)/pk(b+w_)):+5.1f} dB (strongest echo); "
              f"what the body adds to the cabinet against the body alone {20*np.log10(pk(both-w_)/pk(b)):+5.1f} dB", flush=True)

if __name__ == "__main__":
    import sys, time; t0 = time.time()
    {"slab": slab_check, "body": body_check}[sys.argv[1]](); print(f"{time.time()-t0:.0f} s")
