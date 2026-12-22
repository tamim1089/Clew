"""Otter: check of Fox P1.4.13 in the focused picture. G502 west, 1 m, low rows 0.5 to 1.5 m, base against no_furn. Simulated."""
import os, sys, tempfile
os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, neon_hood_reconstruct as H
P = "results/neon/raw_hollow_G502_west_low_%s.npz"; A, B = np.load(P % "v1_base"), np.load(P % "v2_no_furn"); T = tempfile.mkdtemp()
def ref_amp(h):
    from scipy.signal.windows import blackmanharris
    F, tx, rx, a = A["freqs"], A["tx"], A["rx"], float(A["dist"]); w = blackmanharris(len(F)); w /= w.mean(); n = 1 << 12; dL = 3e8 / (n * (F[1] - F[0]))
    L = np.sqrt((rx[:, 0] - tx[:, 0]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2 + (2 * a) ** 2); P = np.abs(np.fft.ifft(h * w, n=n, axis=1)); i = (L / dL).astype(int); v = P[np.arange(len(L)), i]
    xm = .5 * (tx[:, 0] + rx[:, 0]); o = next(w for w in V.WALLS if w["name"] == "west"); s = (np.abs(rx[:, 0] - tx[:, 0]) < .15) & (xm > .6) & (xm < V.OUT["depth"] - .6)
    for u in o.get("windows", []) + o.get("doors", []): s &= ~((xm > u[0] - .5) & (xm < u[1] + .5))
    return np.median(v[s])
def focus(h):
    q = {n: A[n] for n in A.files}; q["H_hollow"] = h; p = f"{T}/raw_hollow_G502_west_f.npz"; np.savez(p, **q); _, x, d, M, _ = H.focus_side_fullband(p, "G502", "west", add_thermal_noise=False); os.remove(p); return x, d, np.asarray(M, float)
ha = A["H_hollow"].astype(complex); hd = ha - B["H_hollow"]; x, d, Ma = focus(ha); _, _, Md = focus(hd); Md += 20 * np.log10(ref_amp(hd) / ref_amp(ha))
ref = 0.
print("focused map, dB against the outer wall; per depth band: median and 90th percentile over the facade of the loudest point")
for lo, hi in ((.3, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 9)):
    k = (d >= lo) & (d < hi); v = ~np.isnan(Ma).all(1); a = np.nanmax(Ma[v][:, k], 1) - ref; f = np.nanmax(Md[v][:, k], 1) - ref
    print(f"depth {lo}-{hi} m: whole scan {np.median(a):5.0f} / {np.percentile(a,90):4.0f}   furniture change {np.median(f):5.0f} / {np.percentile(f,90):4.0f}")
for w in [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]:
    s = (x > w["a"]) & (x < w["b"]) & ~np.isnan(Ma).all(1); k = np.abs(d - w["at"]) <= .12; a = np.nanmax(Ma[s][:, k], 1) - ref; f = np.nanmax(Md[s][:, k], 1) - ref
    print(f"wall {w['name']:12s} {w['at']:5.2f} m: scan at wall {np.median(a):4.0f}, furniture change at same depth {np.median(f):4.0f}, places where change is within 6 dB of the scan {np.mean(f > a - 6):.2f}")
