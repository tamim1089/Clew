"""Copy of the outer wall by the radar's own plate: antenna, wall, plate, wall, antenna. Second way beside screen_behind.one(): plate cross-section 4 pi A^2 / lambda^2 and image antennas. CALCULATED, flat wall, straight in front.
Far plate:   ratio to the first wall echo = R * A / (lambda * 2 a).
Near plate:  the same with the curved wave summed over the plate in two dimensions, point by point: R * |sum exp(-j k (r1 + r2)) dA / (r1 r2)| * 2 a / lambda, r1 = r2 = way from the plate to the image antenna."""
import numpy as np
C = .299792458; F = np.linspace(1.6, 4.8, 65); WALL = -8.
rms = lambda x: 10 * np.log10(np.mean(np.abs(x) ** 2))
far = lambda a, w, h: np.array([w * h / (C / f) / (2 * a) for f in F])
def near(a, w, h, ox=0., oz=0., n=121):
    x, z = (np.linspace(-s / 2, s / 2, n) + o for s, o in ((w, ox), (h, oz))); r = np.sqrt((2 * a) ** 2 + x[:, None] ** 2 + z[None] ** 2); t = np.full(n, 1.); t[[0, -1]] = .5; dA = np.outer(t, t) * w * h / (n - 1) ** 2
    return np.array([(np.exp(-2j * np.pi * f / C * (2 * r - 4 * a)) / r ** 2 * dA).sum() * 2 * a / (C / f) for f in F])
def add_copy(S, n, x, d, f, dist, wall, w=.3, h=.3, share=1.):
    """Finished profile (scan_small.py: S height pair, place, depth, band part; n weights) -> the copy to be added to it. Nothing is traced.
    One more trip to the wall and back delays the echo by 2 dist, so at depth dist + e the copy is the profile at depth e, times the reflection of the wall at this very place, times the plate factor. That is exact as long as both are flat over one band part.
    Wall reflection at a place = its own echo at depth 0, windows included, scaled so that the middle of all places has the strength `wall` (one number per band part, from the wall formula). share: amplitude the plate sends back, 1 = metal, the upper bound.
    Left out: a tilt or sway of the plate, the third trip, the body of the carrier."""
    P = S / np.maximum(n, 1e-9)[:, :, None, None]; i0 = np.abs(d) < .1; e = P[:, :, i0]; j = np.abs(e).argmax(2)[:, :, None]; r = np.take_along_axis(e, j, 2)[:, :, 0]; r = r / np.median(np.abs(r), 1)[:, None] * wall
    g = np.array([(1j * near(dist, w, h)[(F >= a) & (F <= b)]).mean() for a, b in zip(f[:-1], f[1:])]) * share; k = int(round(dist / (d[1] - d[0]))); m = np.zeros_like(P); src = np.where(d[None, None, :, None] < .6, P, 0); m[:, :, k:] = src[:, :, :P.shape[2] - k]      # only the outer wall itself (0.6 m), not the copy of the whole house
    return m * r[:, :, None] * g * np.maximum(n, 1e-9)[:, :, None, None]


if __name__ == "__main__":
    import sys; sys.path[:0] = ["sim/lab"]; import screen_behind as B
    print("dB under the outer wall echo, wall -8 dB, mean over 1.6 to 4.8 GHz:  cross-section | summed over the plate | screen_behind.one() less 6 dB for the doubled way")
    for n, a in (("front", 1.57), ("east", 1.83), ("west", 2.24), ("back", 3.29)):
        for w in (.10, .15, .30, .45): o = np.array([B.one(2 * np.pi * f / C, 2 * a, 2 * a, w) ** 2 for f in F]); print(f"G502 {n:5s} a {a:.2f} m  plate {w * 100:.0f} cm: {rms(far(a, w, w)) + WALL:6.1f} | {rms(near(a, w, w)) + WALL:6.1f} | {rms(o) + WALL - 6.02:6.1f}    at 1.6 / 4.8 GHz {20 * np.log10(abs(near(a, w, w)[0])) + WALL:5.1f} / {20 * np.log10(abs(near(a, w, w)[-1])) + WALL:5.1f}")
