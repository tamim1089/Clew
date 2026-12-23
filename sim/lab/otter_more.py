"""Otter, second mass run: stored scans only, simulated. fold = 8 against 4 MHz tones; corner = wrong lines beside the house corners; g501 = the two features of otter_now.py on the G501 front scan.
  python sim/lab/otter_more.py fold|corner west|front|g501"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
mode = sys.argv[1]; side = sys.argv[2] if len(sys.argv) > 2 else "front" if mode == "g501" else "west"
h = "G501" if mode == "g501" else "G502"; os.environ.update(HARD="1", VILLA=h, SIDE=side)
import numpy as np, crane_far_c as F
S = F.S; TMP = "/tmp/claude-1000/s/314614984985/scratchpad"
if mode == "fold":
    z = dict(np.load("results/neon/raw_hollow_G502_west_far20_pole_fine.npz")); got = {}
    for n, step in (("4 MHz", 1), ("8 MHz", 2)):
        p = f"{TMP}/raw_hollow_G502_west_far20_{n[0]}fold.npz"; np.savez(p, **dict(z, H_hollow=z["H_hollow"][:, ::step].astype(np.complex64), freqs=z["freqs"][::step]))
        q = F.load(p); os.remove(p); l = f"{TMP}/late_{os.path.basename(p)}"
        if os.path.exists(l): os.remove(l)
        got[n] = set((k, round(float(y), 2)) for k, y in F.lines(q, "C")); got[n + "A"] = q["Az"]
    a, b = got["4 MHz"], got["8 MHz"]; both = np.isfinite(got["4 MHzA"]) & (got["4 MHzA"] > -32)
    near = lambda s, t: sum(not any(k == j and abs(x - y) <= .1 for j, y in t) for k, x in s)
    print(f"[P2.4.5] tones every {z['freqs'][1] - z['freqs'][0]:.0f} Hz: drawn 4 MHz {len(a) * .1:.1f} m, 8 MHz {len(b) * .1:.1f} m; only in 4 MHz {near(a, b) * .1:.1f} m, only in 8 MHz {near(b, a) * .1:.1f} m; map change where over -32 dB: median {np.median(np.abs(got['8 MHzA'] - got['4 MHzA'])[both]):.1f} dB")
    sys.exit()
src = f"results/neon/raw_hollow_{h}_{side}_far20_pole{'_back10' if mode == 'g501' else '_aim'}.npz"
q = F.load(src); u, v, W, gap = q["u"], q["v"], q["W"], q["gap"]; full = np.where(np.isfinite(q["Az"]), q["Az"], -999.); P = F.places(q)
if mode == "corner":
    M = F.lines(q, "C"); end = (u <= u[0] + 1.) | (u >= u[-1] - 1.)
    for n, sel in (("end lanes (within 1.5 m of a corner)", end), ("middle lanes", ~end)):
        L = [(k, p) for k, p in M if sel[k]]; w = [p for k, p in L if not any(abs(y - p) <= .3 for y in P[k])]
        print(f"[P2.3.18] {side} {n}: drawn {len(L) * .1:.1f} m, wrong {len(w) * .1:.1f} m ({len(w) / max(len(L), 1):.0%}); wrong depths {sorted(set(np.round(w, 1).tolist()))}")
    sys.exit()
d = dict(np.load(src)); fr = d["freqs"]
def maps(name, tones):
    p = f"{TMP}/raw_hollow_{h}_{side}_far20_{name}.npz"; np.savez(p, **dict(d, H_hollow=d["H_hollow"][:, tones].astype(np.complex64), freqs=fr[tones]))
    out = S.one(p, h, side); os.remove(p); os.remove(f"{TMP}/late_{os.path.basename(p)}"); return np.where(np.isfinite(out[5]), out[5], -999.)
lo = maps("lo", fr <= 2.4e9); hi = maps("hi", fr >= 4.0e9)
print(f"{h} {side}: garden depth {gap:.2f} m, rule C drawn {len(F.lines(q, 'C')) * .1:.1f} m")
free = lambda y: [i for i, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - y) <= .35 for w in W)]
def peak(k, z):
    """depth index of the strongest point of the full map within 0.15 m of z"""
    j = np.flatnonzero(np.abs(v - z) <= .15); return j[np.argmax(full[k, j])] if len(j) else None
def width(k, j):
    a = b = j
    while a > 0 and full[k, a - 1] > full[k, j] - 6: a -= 1
    while b < len(v) - 1 and full[k, b + 1] > full[k, j] - 6: b += 1
    return (b - a) * (v[1] - v[0])
def feats(places):
    T, Wd = [], []
    for k, z in places:
        j = peak(k, z)
        if j is None or full[k, j] <= -32: continue            # only places loud enough to be drawn
        s = slice(max(j - 3, 0), j + 4); T.append(hi[k, s].max() - lo[k, s].max()); Wd.append(width(k, j))
    return np.array(T), np.array(Wd)
def sep(a, b):
    b = np.sort(b); p = float((.5 * (np.searchsorted(b, a) + np.searchsorted(b, a, "right")) / len(b)).mean()); return max(p, 1 - p)
wall_at = [(k, z + .15) for k, m in enumerate(P) for z in m if abs(z + .15 - gap) > .35]
walls = feats(wall_at)
mv = [(k, z + 1.15) for k, m in enumerate(P) for z in m if abs(z + 1.15 - gap) > .35 and not any(abs(z + 1. - y) <= .35 for y in m) and z + 1.15 < v[-1]]
moved = feats(mv)
# other false places: peaks of each lane over -32 dB, more than 0.45 m from every wall there and from the garden depths
other = []
for k in range(len(u)):
    a = full[k]
    for j in range(1, len(v) - 1):
        if a[j] > -32 and a[j] >= a[j - 1] and a[j] > a[j + 1] and abs(v[j] - gap) > .25 and abs(v[j] - 2 * gap) > .25 and not any(abs(v[j] - y - .15) <= .45 for y in P[k]): other.append((k, v[j]))
false = feats(other)
print(f"  wall places {len(wall_at)}, loud {len(walls[0])}; moved 1.0 m places {len(mv)}, loud {len(moved[0])}; other loud false peaks {len(false[0])}")
copy = feats([(k, gap) for k in free(gap)])
for n, i, unit, row in (("high minus low", 0, "dB", "P2.5.5"), ("width", 1, "m", "P2.5.19")):
    a, m, c, o = walls[i], moved[i], copy[i], false[i]
    print(f"  [{row}] {n}: walls median {np.median(a):.2f} {unit}, garden copy {np.median(c):.2f}, other false peaks {np.median(o):.2f} | walls against copy {sep(a, c):.2f}, against other false {sep(a, o):.2f}")
