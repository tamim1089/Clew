"""Fox wave 2: sums on stored scans and villa files. SIMULATED (stored scans) and counted (villa files). G501 to G505 are seen houses."""
import os, sys, glob, subprocess, numpy as np
for s in ("west", "east"):
    for tag in ("low_v1_base", "d100_none_fb40"):
        q = np.load(f"results/neon/raw_hollow_G502_{s}_{tag}.npz"); print(f"P1.8.15 G502 {s} {tag}: {len(q['tx'])} antenna pairs")
    q = np.load(f"results/oneside/around/profile_shell/REAL_hollow_G502_{s}.npz"); print(f"P1.8.15 G502 {s} profile used for the 70/4 % share: {q['S'].shape} (heights, places, depths, bands)")
# stored 20 m hollow-block scans as built (no variant), threshold as in otter_fix.py: -134 dBm, 1 microwatt, 6 dBi
for f in sorted(glob.glob("results/neon/raw_hollow_G50*_far20_pole_*.npz")):
    if "_v_" in f or "_lf" in f: continue
    H = np.load(f)["H_hollow"]; m, n = H.shape; sv = np.linalg.svd(H, compute_uv=False); e = 10 ** ((-134 + 30 - 6) / 20) * (m ** .5 + n ** .5)
    c = np.cumsum(sv ** 2) / np.sum(sv ** 2); k99, k999 = [int(np.searchsorted(c, x) + 1) for x in (.99, .999)]
    print(f"P1.6.9/20 {os.path.basename(f)[11:-4]}: pairs {m}, over noise {(sv > e).sum()}, over 10x {(sv > 10 * e).sum()}, 99 % energy in {k99}, 99.9 % in {k999}")
code = "import sys;sys.path[:0]=['sim'];import villa as V;print(V.OUT.get('neighbours'),V.OUT.keys(),[(w['name'],w['axis'],w['at']) for w in V.BEHIND if 'neig' in w['name']]);print({s:(sum(w[2]<3.5 for w in l),round(sum((w[1]-w[0])*(w[3]-w[2]) for w in l if w[2]<3.5),1)) for s,l in V.OUT['windows'].items()});print(sorted({(w['name'],w['axis'],round(w['at'],2)) for w in V.BEHIND}))"
for k in range(501, 506):
    r = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, HARD="1", VILLA=f"G{k}"), capture_output=True, text=True)
    print(f"P1.8.7 G{k}:", r.stdout.strip() or r.stderr[-300:])
# P1.3.19 (calculated): 20 cm dry wall, er 2.5 to 5: extra range t*(sqrt(er - sin^2) - cos), sideways t*sin*(1 - cos/sqrt(er - sin^2))
for er in (2.5, 5.0):
    for a in (0, 45):
        th = np.radians(a); k = np.sqrt(er - np.sin(th) ** 2)
        print(f"P1.3.19 er {er} at {a} deg: reads {20 * (k - np.cos(th)):.1f} cm deeper, sideways shift {20 * np.sin(th) * (1 - np.cos(th) / k):.1f} cm")
# P1.4.8 (calculated): flat street wall square on, 1 microwatt, 8 dBi, 3.2 GHz, before any front-to-back loss of the antenna
mir = lambda R: -30 + 8 + 20 * np.log10(.094 / (8 * np.pi * R)); rep = 299792458 / (2 * 8e6)
print(f"P1.4.8 8 MHz repeat {rep:.2f} m: house depths 0 to 15 m behind a face 22.08 m away are copied by walls {22.08 + rep:.1f} to {37.08 + rep:.1f} m and {22.08 - rep:.1f} to {37.08 - rep:.1f} m off; 4 MHz first far copy from {22.08 + 2 * rep:.1f} m")
print(f"P1.4.8 echo of a flat wall at 43 m {mir(43) - 6:.0f} dBm, of the house face at 22.1 m {mir(22.1) - 6:.0f} dBm (block wall, 6 dB under a mirror)")
