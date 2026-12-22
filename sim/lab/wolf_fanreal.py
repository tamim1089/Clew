"""Wolf: fans, AC louvre and curtain with the real scan timing. One receiver goes over 32 pairs x tones inside every 0.25 s frame (19.5 us per tone at 401 tones), 480 frames = 120 s,
8 antennas in two rows (2.0 and 0.6 m) 1.0 m from the facade, patterns = the detector's 96 cosines up to 0.4 Hz. Point scatterers, free space, no walls, no noise. Calculated.
Usage: python wolf_fanreal.py wide|narrow snap|seq|rand     snap = every tone at the frame start (the old toy), seq = pairs and tones in order, rand = order shuffled anew each frame"""
import sys, numpy as np
band, mode = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(1); c = 299792458.0
f = np.linspace(1.6e9, 4.8e9, 401)[::4] if band == "wide" else np.arange(2.4e9, 2.4835e9, 4e6); NT = len(f); slot = (np.arange(401)[::4] if band == "wide" else np.arange(NT)); ns = 401 if band == "wide" else NT
ANT = np.linspace(-.7, .7, 8); pairs = [(np.array([ANT[i], -1., z]), np.array([ANT[j], -1., z])) for z in (2.0, .6) for i in (0, 2, 5, 7) for j in (1, 3, 4, 6)]; T = np.array([p[0] for p in pairs], np.float64); R = np.array([p[1] for p in pairs], np.float64)
NF, FR = 480, .25; t_in = ((np.arange(32)[:, None] * ns + slot[None, :]) * (FR / (32 * ns))).ravel()      # time of each pair-tone inside the frame, in order
def times():
    if mode == "snap": return np.zeros((NF, 32 * NT))
    if mode == "seq": return np.tile(t_in, (NF, 1))
    return np.stack([rng.permutation(t_in) for _ in range(NF)])
tm = np.arange(NF)[:, None] * FR + times()                                            # [frame, pair*tone]
k = 2 * np.pi * np.tile(f, 32) / c; pi_ = np.repeat(np.arange(32), NT)
def echo(points):
    """points(t) -> list of (amplitude, xyz[...,3]) at times t [frame, pt]"""
    h = 0
    for a, p in points(tm):
        d = np.sqrt(((p - T[pi_]) ** 2).sum(-1)) + np.sqrt(((p - R[pi_]) ** 2).sum(-1)); h = h + a * np.exp(-1j * (k * d).astype(np.float32))
    return h.astype(np.complex64).T                                                   # [pair*tone, frame]
def vec(x, y, z): x, y, z = np.broadcast_arrays(x, y, z); return np.stack([x, y, z], -1)
X0, Y0 = 1.0, 3.0
def fan(rpm):
    def pts(t):
        for b, a in enumerate((1.0, .9, 1.1)):                                        # one blade 10 % off: gives the shaft line
            th = 2 * np.pi * rpm / 60 * t + 2 * np.pi * b / 3
            for r in (.2, .4, .6): yield a / 3, vec(X0 + r * np.cos(th), Y0 + r * np.sin(th), 2.7)
    return pts
def louvre(t):
    th = np.radians(30) * np.sin(2 * np.pi * t / 6.0)                                 # one swing in 6 s, vane 10 cm
    for x in (-.3, 0, .3): yield 1 / 3, vec(X0 + x, Y0 + .1 * np.sin(th), 2.4 + .1 * np.cos(th))
def curtain(t):
    r = np.random.default_rng(5)
    for x in (-.4, -.2, 0, .2, .4):
        s = sum(np.sin(2 * np.pi * r.uniform(.05, .4) * t + r.uniform(0, 6.3)) for _ in range(4)) / 1.4
        yield .2, vec(X0 + x, Y0 + .02 * s, 1.2)                                      # 2 cm sway, irregular
def person(t): yield 1.0, vec(X0, Y0 + .002 * np.sin(2 * np.pi * .25 * t), 1.2)        # chest +-2 mm, 15 breaths a minute
RPM = [int(x) for x in __import__("os").environ.get("RPM", "60,90,150,200,250,300").split(",")]
cases = [("person breathing", person)] + [(f"fan {r} rpm", fan(r)) for r in RPM] + [("AC louvre", louvre), ("curtain", curtain)]
gx, gy = np.meshgrid(np.arange(-2, 4.01, .2), np.arange(1, 6.01, .2)); S = np.concatenate([np.stack([gx.ravel(), gy.ravel(), np.full(gx.size, z)], 1) for z in (1.2, 2.7)])
ds = np.sqrt(((S[:, None] - T[None]) ** 2).sum(-1)) + np.sqrt(((S[:, None] - R[None]) ** 2).sum(-1))
A = np.exp(1j * (ds[:, :, None] * (2 * np.pi * f / c)[None, None])).astype(np.complex64).reshape(len(S), -1) / (32 * NT)
B = np.array([np.cos(np.pi * q * (np.arange(NF) + .5) / NF) for q in range(1, 97)], np.float32); B /= np.linalg.norm(B, axis=1)[:, None]
own = np.argmin(((S - [X0, Y0, 1.2]) ** 2).sum(1)); far = np.hypot(S[:, 0] - X0, S[:, 1] - Y0) > 1.0; low = S[:, 2] < 2
P0 = None
for name, pts in cases:
    Y = A @ echo(pts); C = Y @ B.T.astype(np.complex64); E = (np.abs(C) ** 2).sum(1)
    if P0 is None: P0 = E[own]; print(band, mode, f"person: energy at own spot {10*np.log10(P0):.2f} dB (absolute)"); continue
    print(band, mode, f"{name:12s} in the breathing patterns, dB against the person: in the person's cell {10*np.log10(E[own]/P0):6.1f} | strongest at person height anywhere {10*np.log10(E[low].max()/P0):6.1f} | strongest over 1 m away {10*np.log10(E[far & low].max()/P0):6.1f}")
