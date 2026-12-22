"""Seal: numbers for my rows at 20 m outside the garden wall. Calculated; the scan is the simulated far west-side scan."""
import numpy as np
c = 299792458.; db = lambda a: 20 * np.log10(a)
z = np.load("/home/hex/Clew/results/neon/raw_hollow_G502_west_far20_pole.npz", allow_pickle=True)
H, tx, rx = z["H_hollow"], z["tx"], z["rx"]
print("scan seconds", float(z["elapsed_s"]), "rays", int(z["rays"]))
key = np.round(np.c_[rx[:, 2], (rx - tx)], 2); u, g = np.unique(key, axis=0, return_inverse=True)
errs, r1, r4 = [], [], []
for k in range(len(u)):
    i = np.where(g.ravel() == k)[0]
    ax = int(np.argmax(np.ptp(rx[i], axis=0))); i = i[np.argsort(rx[i, ax])]; M = H[i]
    if len(i) < 8: continue
    s = np.linalg.svd(M, compute_uv=False); e = np.cumsum(s**2) / np.sum(s**2)
    r1.append(np.searchsorted(e, .99) + 1); r4.append(np.searchsorted(e, .9999) + 1)
    errs.append(db(np.linalg.norm((M[:-2:2] + M[2::2]) / 2 - M[1:-1:2]) / np.linalg.norm(M[1:-1:2])))
    step = float(np.median(np.diff(rx[i, ax])))
print(f"lines {len(errs)}, step {step:.2f} m, rank 99% {np.median(r1):.0f}, 99.99% {np.median(r4):.0f}, every second place guessed: {np.median(errs):.0f} dB")
# listening to other senders inside: source 3 m behind the outer wall, listener 1 m or 22 m outside it
print(f"signals of opportunity, extra free-space loss from 1 m to 22 m: {db(25 / 4):.0f} dB; a source 6 m inside: {db(28 / 7):.0f} dB")
# sound leaving a 3 x 3 m patch of wall, heard at 1 m or 22 m (on-axis square source approximated by r^2 + A/pi)
A = 9.; print(f"sound through a wall patch: {10 * np.log10((22**2 + A/np.pi) / (1 + A/np.pi)):.0f} dB weaker at 22 m than at 1 m (garden wall not counted)")
# sight line over a 2.0 m garden wall 20 m from the eye, house face 22.1 m
for h in (1.7, 2.8, 3.66): print(f"eye {h} m: house face hidden below {h + (2 - h) * 22.1 / 20:.2f} m")
for name, mrad in (("160 px, 57 deg", 57 / 160 * 17.453), ("320 px, 57 deg", 57 / 320 * 17.453), ("640 px, 25 deg", 25 / 640 * 17.453)):
    print(f"thermal {name}: one pixel is {mrad * 22.1 / 10:.1f} cm at 22.1 m")
print(f"muons: both-ends rate falls (22/3)^2 = {(22/3)**2:.0f} times before the flatter angle: 3.2 h becomes {3.2 * (22/3)**2:.0f} h or more")
for f, what in ((2.4e9, "people"), (3.2e9, "walls")):
    for d in (1e-4, 1e-3): print(f"sway {d*1e3} mm at {f/1e9} GHz leaves wall echo {db(2 * np.sin(2*np.pi*f*d/c)):.0f} dB, person is at -88 dB")
# share of an all-round sender's rays that start toward a 15 x 7 m house face
for d in (1.0, 22.1):
    a, b = 7.5, 3.5; om = 4 * np.arctan(a * b / (d * np.sqrt(d*d + a*a + b*b))); print(f"face at {d} m takes {100 * om / (4*np.pi):.1f} % of the rays")
