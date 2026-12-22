"""A panel of 2 x 2 patches in place of each single patch: factor on the field of a path, by its direction at the antenna and by tone. Simulated.
Single patch: 3GPP TR 38.901 pattern as in walk.py (8 dBi, 65 degrees, FB_DB front to back). Panel: the same patch four times, 7.5 cm apart (panel about 15 x 15 cm), fed alike. For equal power into the panel the gain is worked out at every tone from the
whole pattern (integral over all directions), so it is below 6 dB at low tones, where the patches are close together in wavelengths, and side beams at high tones are in it. Not in it: losses in the feed, coupling between the patches."""
import numpy as np
D = 0.075; C0 = 299792458.
def patch_db(az, el, fb=20.): return -np.minimum(np.minimum(12 * (np.degrees(el) / 65) ** 2, fb) + np.minimum(12 * (np.degrees(az) / 65) ** 2, fb), fb)
def af(az, el, f): k = np.pi * f * D / C0; return np.cos(k * np.sin(az) * np.cos(el)) * np.cos(k * np.sin(el))
def ratio(f, fb=20.):
    """(gain of the panel straight ahead) / (gain of the patch straight ahead), as a power ratio, same power put in"""
    az = np.radians(np.arange(-179.5, 180)); el = np.radians(np.arange(-89.5, 90)); A, E = np.meshgrid(az, el); w = np.cos(E) * 10 ** (patch_db(A, E, fb) / 10); return w.sum() / (w * af(A, E, f) ** 2).sum()
def factor(u, yaw_xy, tones, fb=20.):
    """u [path, 3] unit direction leaving the antenna, yaw_xy [path, 2] unit vector the antenna looks along -> [path, tone]"""
    az = np.arctan2(yaw_xy[:, 0] * u[:, 1] - yaw_xy[:, 1] * u[:, 0], (yaw_xy * u[:, :2]).sum(1)); el = np.arcsin(np.clip(u[:, 2], -1, 1)); return np.stack([np.sqrt(ratio(f, fb)) * af(az, el, f) for f in tones], 1)
if __name__ == "__main__":
    for f in (1.6e9, 2.4e9, 3.2e9, 4e9, 4.8e9):
        a = np.radians(np.arange(0, 90, .5)); p = lambda x: 20 * np.log10(np.abs(x) + 1e-9); one = patch_db(a, 0 * a); four = one + p(af(a, 0 * a, f)); hw = lambda q: 2 * np.degrees(a[np.argmax(q < -3)]); r = 10 * np.log10(ratio(f)); print(f"{f / 1e9:.1f} GHz: straight ahead {r:+.1f} dB, beam {hw(four):.0f} deg (single {hw(one):.0f}); change at 15, 30, 45, 60 deg:", [round(float(r + p(af(np.radians(x), 0., f))), 1) for x in (15, 30, 45, 60)])
