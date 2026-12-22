"""Two boxes, one sends, one listens (lynx). Calculated only. 2.45 GHz, 14 dBm e.i.r.p., 14 dBi listening panel, person 0.3 m2 with -5 dB breathing,
house block 12.5 dB each leg, pole 2.8 m over the garden wall 13.5 dB each leg (as lynx_far_radio.py), wall face -8 dB. Antenna pattern: Gaussian, 3 dB at 17.5 deg off (35 deg beam), floor -20 dB. ASSUMED."""
import numpy as np
lam = .122; EIRP, G = 14, 14; L = lambda x: 10 * np.log10(x)
pat = lambda aim, to: -min(12 * (np.degrees(np.arccos(np.clip(np.dot(aim, to) / np.linalg.norm(aim) / np.linalg.norm(to), -1, 1))) / 35) ** 2, 20)
fs = lambda d: EIRP + G + 20 * np.log10(lam / (4 * np.pi * d))
P = np.array((7.5, 5.))                                   # sitting person, 5 m behind the front face (x across the house, y away from the street)
def person(T, R):
    d1, d2 = np.linalg.norm(P - T), np.linalg.norm(R - P)
    cosb = np.dot(T - P, R - P) / d1 / d2; beta = np.arccos(np.clip(cosb, -1, 1))
    pr = EIRP + G + 20 * np.log10(lam) + L(.3) - 30 * np.log10(4 * np.pi) - 20 * np.log10(d1 * d2) - 2 * 12.5 - 2 * 13.5 - 5
    return pr + 20 * np.log10(max(np.cos(beta / 2), .1)), np.degrees(beta)
def mirror(T, R, axis, c, lo, hi):                          # flat wall axis=c spanning lo..hi on the other coordinate
    o = 1 - axis; dt, dr = T[axis] - c, R[axis] - c
    out = -1 if c == 0 else 1                           # a face is only seen from its outer side
    if dt * out <= 0 or dr * out <= 0: return None
    hit = T[o] + (R[o] - T[o]) * abs(dt) / (abs(dt) + abs(dr))
    if not lo <= hit <= hi: return None
    I = T.copy(); I[axis] = 2 * c - T[axis]; H = np.zeros(2); H[axis] = c; H[o] = hit
    return fs(np.linalg.norm(R - I)) - 8 + pat(P - T, H - T) + pat(P - R, H - R)
for name, T, R in [("street, 5 m apart", (5, -22.1), (10, -22.1)), ("street, 10 m apart", (2.5, -22.1), (12.5, -22.1)), ("street, 20 m apart", (-2.5, -22.1), (17.5, -22.1)),
                   ("both right of house, mid off end", (10, -22.1), (26, -22.1)), ("corner, close: 8 m + 8 m out", (-2, -8), (-8, 2)),
                   ("street + west side (corner)", (7.5, -22.1), (-22.1, 5.)), ("street + back (opposite)", (7.5, -22.1), (7.5, 34.1))]:
    T, R = np.array(T, float), np.array(R, float)
    d = np.linalg.norm(R - T); direct = fs(d) + pat(P - T, R - T) + pat(P - R, T - R)
    walls = {n: mirror(T, R, *a) for n, a in (("front face", (1, 0., 0, 15)), ("west face", (0, 0., 0, 12)), ("east face", (0, 15., 0, 12)), ("back face", (1, 12., 0, 15)))}
    walls = {k: v for k, v in walls.items() if v is not None}
    p, beta = person(T, R); big = max([direct] + list(walls.values()))
    print(f"{name:30s} person {p:6.1f} dBm (angle {beta:3.0f} deg) | direct {direct:5.0f} at {d:4.1f} m | mirrors " + (", ".join(f"{k} {v:.0f}" for k, v in walls.items()) or "none") + f" | strongest over person {big - p:3.0f} dB")
